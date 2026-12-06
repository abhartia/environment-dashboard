#!/usr/bin/env python3
"""Check the live site for SEO regressions. No credentials needed (ported from gigabiome).

    uv run --project tools/seo tools/seo/seo_audit.py
    uv run --project tools/seo tools/seo/seo_audit.py --json
    uv run --project tools/seo tools/seo/seo_audit.py --base-url https://<preview>.environmentdashboard.pages.dev

Exit codes: 0 every check passed, 1 at least one FAIL, 2 the site was unreachable. Warnings never fail.

The build (`web/scripts/check-build.mjs`) already guards the static export: provenance, licence classes, canonicals
and copy rules. A page cannot ship without passing it. This audit checks what only exists once the site is deployed:
redirects, headers, the deployed build matching the repo, Cloudflare's own additions (a managed robots.txt is
prepended to ours, and robots.txt is first match wins), the analytics tags (inlined at build time: a missing variable
gives zero data and no error), and what each sitemap URL actually serves.
"""

from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import CHAPTERS, page_type, sitemap_urls  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
UA = "envdash-seo-audit/1.0 (+https://environmentdashboard.org)"
TIMEOUT = 30
AI_AGENTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot",
             "Google-Extended"]
GA_ORIGINS = ("googletagmanager.com", "google-analytics.com")


@dataclass
class Audit:
    results: list[dict] = field(default_factory=list)

    def add(self, name: str, status: str, detail: str = "") -> None:
        self.results.append({"check": name, "status": status, "detail": detail})

    def ok(self, name: str, detail: str = "") -> None:
        self.add(name, "PASS", detail)

    def fail(self, name: str, detail: str) -> None:
        self.add(name, "FAIL", detail)

    def warn(self, name: str, detail: str) -> None:
        self.add(name, "WARN", detail)

    @property
    def failed(self) -> bool:
        return any(r["status"] == "FAIL" for r in self.results)


def get(url: str, **kw) -> requests.Response:
    return requests.get(url, headers={"User-Agent": UA}, timeout=TIMEOUT, **kw)


def meta(html: str, name: str) -> str | None:
    m = re.search(rf'<meta\s+(?:name|property)="{re.escape(name)}"\s+content="([^"]*)"', html)
    # The attribute as a reader sees it: entities like &#x27; are one character, not six.
    return htmllib.unescape(m.group(1)) if m else None


def json_ld(html: str) -> list:
    return [json.loads(b) for b in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)]


def ld_types(node) -> set[str]:
    if isinstance(node, list):
        return set().union(*(ld_types(n) for n in node)) if node else set()
    if not isinstance(node, dict):
        return set()
    t = node.get("@type")
    found = set(t if isinstance(t, list) else [t] if t else [])
    for v in node.values():
        if isinstance(v, dict | list):
            found |= ld_types(v)
    return found


def check_redirects(audit: Audit, base: str) -> None:
    host = urlsplit(base).hostname
    twin = host.removesuffix(".org") + ".com"
    target = f"{base}/data"
    bad = []
    for src in (f"http://{host}/data", f"https://www.{host}/data", f"https://{twin}/data", f"https://www.{twin}/data"):
        r = requests.get(src, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=False)
        loc = r.headers.get("location", "").rstrip("/")
        hops = 0
        while r.status_code in (301, 308) and loc != target and hops < 2:  # http://www may hop via https://www
            r = requests.get(loc, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=False)
            loc = r.headers.get("location", "").rstrip("/")
            hops += 1
        if r.status_code not in (301, 308) or loc != target:
            bad.append(f"{src} -> {r.status_code} {loc or '(no location)'}")
    if bad:
        audit.fail("redirects", "; ".join(bad) + f" (expected a permanent redirect to {target})")
    else:
        audit.ok("redirects", f"http, www and .{twin.split('.')[-1]} reach the https apex permanently")


def check_robots(audit: Audit, base: str) -> None:
    body = get(f"{base}/robots.txt").text
    if f"Sitemap: {base}/sitemap.xml" not in body:
        audit.fail("robots sitemap", "robots.txt does not name the sitemap")
    else:
        audit.ok("robots sitemap")
    # Group the file and find, for each AI agent, the FIRST group that names it: that one decides.
    groups, agents, rules = [], [], []
    for line in body.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = (s.strip() for s in line.split(":", 1))
        if k.lower() == "user-agent":
            if rules:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v.lower())
        elif k.lower() in ("allow", "disallow"):
            rules.append((k.lower(), v))
    if agents:
        groups.append((agents, rules))
    blocked = []
    for agent in AI_AGENTS:
        group = next((g for g in groups if agent.lower() in g[0]), None) or next(
            (g for g in groups if "*" in g[0]), None
        )
        if group and ("disallow", "/") in group[1] and ("allow", "/") not in group[1]:
            blocked.append(agent)
    if blocked:
        audit.fail("AI crawler access", f"robots.txt disallows {', '.join(blocked)} (check Cloudflare AI Crawl Control)")
    else:
        audit.ok("AI crawler access", f"{len(AI_AGENTS)} AI agents allowed")
    if "content-signal" in body.lower():
        audit.warn("robots content signal", "a Content-Signal line is present (Cloudflare managed robots.txt?)")


def check_sitemap_pages(audit: Audit, base: str, entries: list[dict]) -> dict[str, str]:
    """Fetch every sitemap URL once; per-page checks; returns url -> html for the checks that follow."""
    pages: dict[str, str] = {}
    problems: list[str] = []
    long_desc: list[str] = []
    today = datetime.now(UTC).date().isoformat()
    titles: dict[str, str] = {}
    for e in entries:
        url = e["loc"]
        if not url.startswith(base):
            problems.append(f"{url}: not on {base}")
            continue
        if e["lastmod"] and e["lastmod"][:10] > today:
            problems.append(f"{url}: lastmod {e['lastmod']} is in the future")
        r = get(url, allow_redirects=False)
        if r.status_code != 200:
            problems.append(f"{url}: HTTP {r.status_code}")
            continue
        html = r.text
        pages[url] = html
        path = url[len(base) :] or "/"
        canon = re.search(r'<link rel="canonical" href="([^"]+)"', html)
        if not canon or canon.group(1) != url:
            problems.append(f"{path}: canonical {canon.group(1) if canon else None}")
        robots = (meta(html, "robots") or "") + " " + r.headers.get("x-robots-tag", "")
        if "noindex" in robots:
            problems.append(f"{path}: in the sitemap but serves noindex")
        title = re.search(r"<title>([^<]*)</title>", html)
        if not title:
            problems.append(f"{path}: no <title>")
        else:
            titles.setdefault(title.group(1), path)
            if titles[title.group(1)] != path:
                problems.append(f"{path}: same <title> as {titles[title.group(1)]}")
        desc = meta(html, "description")
        if not desc:
            problems.append(f"{path}: no meta description")
        elif len(desc) > 165:
            long_desc.append(f"{path} ({len(desc)})")
        try:
            json_ld(html)
        except json.JSONDecodeError as ex:
            problems.append(f"{path}: JSON-LD does not parse ({ex})")
        if not meta(html, "og:image"):
            problems.append(f"{path}: no og:image")
    if long_desc:
        audit.warn("description length", f"{len(long_desc)} over 165 characters, truncated in results: {', '.join(long_desc[:6])}")
    if problems:
        audit.fail(
            "sitemap pages", "; ".join(problems[:12]) + (f" (+{len(problems) - 12} more)" if len(problems) > 12 else "")
        )
    else:
        audit.ok("sitemap pages", f"{len(entries)} URLs: 200, self-canonical, indexable, titled, described, parseable JSON-LD")
    return pages


def check_og_images(audit: Audit, pages: dict[str, str]) -> None:
    bad = []
    for url in {meta(h, "og:image") for h in pages.values()} - {None}:
        r = requests.head(url, headers={"User-Agent": UA}, timeout=TIMEOUT, allow_redirects=True)
        if r.status_code != 200 or r.headers.get("content-type", "").split(";")[0] != "image/png":
            bad.append(f"{url}: {r.status_code} {r.headers.get('content-type')}")
    if bad:
        audit.fail("OG images", "; ".join(bad[:6]))
    else:
        audit.ok("OG images", "every og:image is served as image/png")


def check_structured_data(audit: Audit, base: str, pages: dict[str, str]) -> None:
    """Dataset markup is for redistributable data only: a no-derivatives or display-only indicator has no download
    to describe (AGENTS.md rule 6), so its page carries none. Which is which comes from the live catalogue."""
    r = get(f"{base}/data/v1/catalog.json")
    r.raise_for_status()
    downloadable = {"/data/" + e["id"].replace(".", "/") for e in r.json()["indicators"] if e["downloadable"]}
    need = {"home": {"Organization", "WebSite"}}
    missing = []
    for url, html in pages.items():
        path = url[len(base) :] or "/"
        want = need.get(page_type(path), set()) | ({"Dataset"} if path in downloadable else set())
        have = ld_types(json_ld(html))
        if want - have:
            missing.append(f"{path} lacks {', '.join(sorted(want - have))}")
    if missing:
        audit.fail("structured data", "; ".join(missing[:8]) + (f" (+{len(missing) - 8} more)" if len(missing) > 8 else ""))
    else:
        audit.ok("structured data", "Organization+WebSite on home, Dataset on every redistributable data page")


def check_llms(audit: Audit, base: str) -> None:
    r = get(f"{base}/llms.txt")
    if r.status_code != 200:
        audit.fail("llms.txt", f"HTTP {r.status_code}")
        return
    absent = [c for c in CHAPTERS if f"{base}/{c})" not in r.text]
    if absent:
        audit.warn("llms.txt", f"chapters not listed: {', '.join(absent)}")
    else:
        audit.ok("llms.txt", "lists every chapter")


def sitemap_path(loc: str) -> str:
    return urlsplit(loc).path or "/"


def check_deployed_build(audit: Audit, entries: list[dict]) -> None:
    """The live sitemap against the one the repo last built. A difference means work that was built and not deployed,
    or a deploy from somewhere else. Compared by path, because a local build may take another origin."""
    local = REPO / "web" / "out" / "sitemap.xml"
    if not local.exists():
        audit.warn("deployed build", "no local web/out/sitemap.xml to compare (run `npm run build` in web/)")
        return
    live = {(sitemap_path(e["loc"]), e["lastmod"]) for e in entries}
    built = {(sitemap_path(e["loc"]), e["lastmod"]) for e in sitemap_urls(local.read_text(encoding="utf-8"))}
    if live == built:
        audit.ok("deployed build", "live sitemap matches the local build")
    else:
        only_built = sorted(u for u, _ in built - live)
        only_live = sorted(u for u, _ in live - built)
        audit.warn("deployed build", f"local build not live: {only_built[:6]}; live not in local build: {only_live[:6]}")


def once_indexed(snapshots: list[dict]) -> set[str]:
    """Every URL that URL Inspection called indexed in any committed signals snapshot."""
    urls: set[str] = set()
    for snap in snapshots:
        ic = snap.get("sources", {}).get("index_coverage", {})
        if ic.get("status") != "ok":
            continue
        for u in ic["data"]["urls"]:
            if u.get("coverage") == "Submitted and indexed":
                urls.add(u["url"])
    return urls


def check_dropped_indexed(audit: Audit, base: str, entries: list[dict]) -> None:
    """A URL Google indexed that has left the sitemap (a retired vintage, a renamed page) loses its ranking and every
    answer that cites it, unless it permanently redirects to a page still in the sitemap. Learned 2026-12-06, when
    the weekly data run retired /data/heat/lancet-2025/heatwave-days-global (indexed, ranked, a ChatGPT landing) for
    its 2026 successor with no redirect."""
    snapshots = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "data" / "signals").glob("*.json"))]
    live = {e["loc"] for e in entries}
    dropped = sorted(u for u in once_indexed(snapshots) - live if u.startswith(base))
    if not dropped:
        audit.ok("dropped indexed URLs", "every URL Google has indexed is still in the sitemap")
        return
    loose: list[str] = []
    for url in dropped:
        # A query string reaches the deployment rather than an edge copy of a file it no longer has.
        r = get(f"{url}?audit=1", allow_redirects=False)
        target = (r.headers.get("location") or "").split("?")[0]
        target = target if target.startswith("http") else f"{base}{target}"
        if r.status_code in (301, 308) and target in live:
            continue
        loose.append(f"{url[len(base):]} (HTTP {r.status_code}{', to ' + target[len(base):] if target != base else ''})")
    if loose:
        audit.warn("dropped indexed URLs", f"{len(loose)} indexed URL(s) left the sitemap with no permanent redirect "
                   f"to a sitemap page: {', '.join(loose[:6])}")
    else:
        audit.ok("dropped indexed URLs", f"{len(dropped)} left the sitemap, each redirecting permanently to one in it")


def check_analytics(audit: Audit, base: str, home: str) -> None:
    if "static.cloudflareinsights.com/beacon.min.js" in home and "data-cf-beacon" in home:
        audit.ok("analytics beacon", "Cloudflare Web Analytics beacon on the home page")
    else:
        audit.fail("analytics beacon", "no Web Analytics beacon: set NEXT_PUBLIC_CF_BEACON_TOKEN and redeploy")
    # gtag is rendered on the client (only on this host, after the consent state is read), so the measurement ID is
    # in the JavaScript, not the HTML.
    ids: set[str] = set()
    for src in set(re.findall(r'src="(/_next/static/[^"]+\.js)"', home)):
        ids |= set(re.findall(r"G-[A-Z0-9]{6,}", get(base + src).text))
    if len(ids) == 1:
        audit.ok("GA4 tag", f"{ids.pop()} in the deployed bundle")
    else:
        audit.fail("GA4 tag", f"expected one GA4 measurement ID in the home page's scripts, found {sorted(ids) or 'none'}: "
                   "set NEXT_PUBLIC_GA_MEASUREMENT_ID and redeploy")


def check_headers(audit: Audit, base: str) -> None:
    r = get(f"{base}/")
    missing = [h for h in ("strict-transport-security", "x-content-type-options", "content-security-policy") if h not in r.headers]
    if missing:
        audit.fail("security headers", f"missing {', '.join(missing)} (web/public/_headers)")
        return
    audit.ok("security headers")
    csp = r.headers["content-security-policy"]
    blocked = [o for o in GA_ORIGINS if o not in csp]
    if blocked:
        audit.fail("CSP allows analytics", f"Content-Security-Policy does not allow {', '.join(blocked)}: GA4 cannot load")
    else:
        audit.ok("CSP allows analytics")
    d = get(f"{base}/data/v1/catalog.json")
    if d.status_code != 200 or d.headers.get("access-control-allow-origin") != "*":
        audit.fail("open data", f"/data/v1/catalog.json: HTTP {d.status_code}, CORS {d.headers.get('access-control-allow-origin')}")
    else:
        audit.ok("open data", "catalogue served with CORS *")


def check_soft_404(audit: Audit, base: str) -> None:
    r = get(f"{base}/this-page-does-not-exist-{datetime.now(UTC):%Y%m%d}", allow_redirects=False)
    if r.status_code == 404:
        audit.ok("404", "unknown paths answer 404")
    else:
        audit.fail("404", f"unknown path answered {r.status_code} (soft 404)")


def check_previews_noindex(audit: Audit) -> None:
    r = get("https://environmentdashboard.pages.dev/")
    if "noindex" in r.headers.get("x-robots-tag", ""):
        audit.ok("preview noindex", "environmentdashboard.pages.dev sends X-Robots-Tag: noindex")
    else:
        audit.fail("preview noindex", "environmentdashboard.pages.dev is indexable: a duplicate of the whole site")


def check_indexnow_key(audit: Audit, base: str) -> None:
    keys = [p.stem for p in (REPO / "web" / "public").glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]
    if len(keys) != 1:
        audit.fail("IndexNow key", f"expected one key file in web/public, found {len(keys)}")
        return
    r = get(f"{base}/{keys[0]}.txt")
    if r.status_code == 200 and r.text.strip() == keys[0]:
        audit.ok("IndexNow key", "served")
    else:
        audit.fail("IndexNow key", f"HTTP {r.status_code}: submissions would be rejected with 403")


def run(base: str) -> Audit:
    audit = Audit()
    try:
        home = get(f"{base}/")
    except requests.RequestException as e:
        audit.fail("reachable", f"{type(e).__name__}: {e}")
        return audit
    if home.status_code != 200:
        audit.fail("reachable", f"HTTP {home.status_code}")
        return audit
    audit.ok("reachable")
    if "noindex" in (meta(home.text, "robots") or "") + home.headers.get("x-robots-tag", ""):
        audit.fail("home indexable", "the home page serves noindex")
    check_redirects(audit, base)
    check_robots(audit, base)
    sm = get(f"{base}/sitemap.xml")
    if sm.status_code != 200:
        audit.fail("sitemap", f"HTTP {sm.status_code}")
        return audit
    entries = sitemap_urls(sm.text)
    audit.ok("sitemap", f"{len(entries)} URLs")
    pages = check_sitemap_pages(audit, base, entries)
    check_og_images(audit, pages)
    check_structured_data(audit, base, pages)
    check_llms(audit, base)
    check_deployed_build(audit, entries)
    check_dropped_indexed(audit, base, entries)
    check_analytics(audit, base, home.text)
    check_headers(audit, base)
    check_soft_404(audit, base)
    check_previews_noindex(audit)
    check_indexnow_key(audit, base)
    return audit


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base-url", default="https://environmentdashboard.org")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    audit = run(args.base_url.rstrip("/"))
    if args.json:
        print(json.dumps(audit.results, indent=1))
    else:
        for r in audit.results:
            print(f"{r['status']:5} {r['check']:22} {r['detail']}")
        n = {s: sum(r["status"] == s for r in audit.results) for s in ("PASS", "WARN", "FAIL")}
        print(f"\n{n['PASS']} passed, {n['WARN']} warnings, {n['FAIL']} failed")
    if audit.results and audit.results[0]["check"] == "reachable" and audit.results[0]["status"] == "FAIL":
        return 2
    return 1 if audit.failed else 0


if __name__ == "__main__":
    sys.exit(main())
