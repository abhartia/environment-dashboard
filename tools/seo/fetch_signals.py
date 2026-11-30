#!/usr/bin/env python3
"""Step one of every SEO run: pull every source, write the day's snapshot, print the digest.

    uv run --project tools/seo tools/seo/fetch_signals.py
    uv run --project tools/seo tools/seo/fetch_signals.py --compare 7     # deltas against a week ago
    uv run --project tools/seo tools/seo/fetch_signals.py --skip index_coverage

Writes, both committed (aggregates only: counts, page paths, referring hosts, countries and the queries Search
Console reports, which already withholds rare ones; never an IP address or anything typed into the site):

    tools/seo/data/signals/<YYYY-MM-DD>.json   every source's result for the day
    tools/seo/data/crawl.json                  crawler fetches per family per day, accumulated across runs.
                                               Cloudflare's free plan keeps the request log for days, not months,
                                               so this file is the only long series of crawling.

Exits 1 when no ground-truth source (Search Console, Bing, Web Analytics, GA4) answered: that is a blind run, and
the routine should say so rather than invent work.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from sources import (  # noqa: E402
    fetch_bing,
    fetch_cloudflare,
    fetch_ga4,
    fetch_index_coverage,
    fetch_search_console,
    fetch_web_analytics,
    page_type,
)

DATA = Path(__file__).resolve().parent / "data"
SIGNALS = DATA / "signals"
CRAWL = DATA / "crawl.json"
GROUND_TRUTH = ("search_console", "bing", "web_analytics", "ga4")

FETCHERS = {
    "search_console": fetch_search_console,
    "index_coverage": fetch_index_coverage,
    "ga4": fetch_ga4,
    "bing": fetch_bing,
    "cloudflare": fetch_cloudflare,
    "web_analytics": fetch_web_analytics,
}


def snapshot_path(day: date) -> Path:
    return SIGNALS / f"{day.isoformat()}.json"


def load_snapshot(day: date) -> dict | None:
    p = snapshot_path(day)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def nearest_before(day: date, max_back: int = 4) -> dict | None:
    """The snapshot on `day`, or the closest one up to `max_back` days earlier (runs can be missed)."""
    for back in range(max_back + 1):
        snap = load_snapshot(day - timedelta(days=back))
        if snap:
            return snap
    return None


def merge_crawl(cloudflare: dict, ledger: dict | None = None, now: datetime | None = None) -> dict:
    """Fold today's per-day crawler counts into the ledger. A date pulled again is replaced, not added to: the newer
    pull of a day is the more complete one (today's partial day gets finished tomorrow)."""
    now = now or datetime.now(UTC)
    ledger = ledger or {"by_family": {}, "pulled": {}}
    pulled_days = {(now.date() - timedelta(days=i)).isoformat() for i in range(7)} - set(
        cloudflare.get("crawl_days_missing", {})
    )
    for family, fam in cloudflare.get("crawlers", {}).items():
        series = ledger["by_family"].setdefault(family, {})
        for day in pulled_days:
            if day in fam["by_date"]:
                series[day] = fam["by_date"][day]
            else:
                series.pop(day, None)
    for family, series in ledger["by_family"].items():
        if family not in cloudflare.get("crawlers", {}):
            for day in pulled_days:
                series.pop(day, None)
    for day in pulled_days:
        ledger["pulled"][day] = now.isoformat(timespec="seconds")
    ledger["by_family"] = {f: dict(sorted(s.items())) for f, s in sorted(ledger["by_family"].items())}
    ledger["pulled"] = dict(sorted(ledger["pulled"].items()))
    return ledger


def _delta(now: float | int | None, then: float | int | None) -> str:
    if now is None:
        return "missing"
    if then is None:
        return f"{now}"
    d = now - then
    return f"{now} ({'+' if d >= 0 else ''}{round(d, 3)})"


def _get(snap: dict | None, *path):
    node = snap
    for key in path:
        if not isinstance(node, dict) or key not in node:
            return None
        node = node[key]
    return node


def digest(snap: dict, prev: dict | None) -> None:
    src = snap["sources"]
    print(f"# Signals {snap['date']}" + (f"  (compared with {prev['date']})" if prev else ""))
    print("\n## Sources")
    for name, res in src.items():
        print(f"  {name:15} {res['status']}" + (f"  - {res['reason']}" if res["reason"] else ""))

    gsc = _get(src, "search_console", "data")
    if gsc:
        print("\n## Google Search (28 days, by date)")
        for k in ("clicks", "impressions"):
            print(f"  {k:12} {_delta(gsc['totals'][k], _get(prev, 'sources', 'search_console', 'data', 'totals', k))}")
        print("  top queries:")
        for q in sorted(gsc["queries"], key=lambda r: -r["impressions"])[:15]:
            print(f"    {q['impressions']:>5} imp {q['clicks']:>3} clk  pos {q['position']:5.1f}  {q['query']}")
        low = [p for p in gsc["pages"] if p["impressions"] >= 20 and p["ctr"] < 0.01]
        if low:
            print("  ranked and ignored (>=20 impressions, CTR < 1%):")
            for p in sorted(low, key=lambda r: -r["impressions"]):
                print(f"    {p['impressions']:>5} imp  pos {p['position']:5.1f}  {p['page']}")

    cov = _get(src, "index_coverage", "data")
    if cov:
        print("\n## Index coverage (every sitemap URL, URL Inspection)")
        by_type: dict[str, Counter] = {}
        for u in cov["urls"]:
            by_type.setdefault(u["type"], Counter())[u["coverage"] or "none"] += 1
        for t, c in sorted(by_type.items()):
            print(f"  {t:12} " + ", ".join(f"{n} {state}" for state, n in c.most_common()))
        for s in cov["sitemaps"]:
            print(f"  sitemap {s['path']}: submitted {s['submitted']}, last downloaded {s['lastDownloaded']}")

    ga = _get(src, "ga4", "data")
    if ga:
        print("\n## Readers who allow analytics (GA4, 28 days)")
        for k in ("sessions", "engagedSessions", "screenPageViews"):
            print(f"  {k:16} {_delta(ga['totals'][k], _get(prev, 'sources', 'ga4', 'data', 'totals', k))}")
        if ga["ai_assistants"]:
            print("  AI assistants: " + ", ".join(f"{n} {a['sessions']}" for n, a in ga["ai_assistants"].items()))
        views = Counter()
        for row in ga["views"]:
            views[page_type(row["pagePathPlusQueryString"])] += row["screenPageViews"]
        print("  views by page type: " + ", ".join(f"{t} {n}" for t, n in views.most_common()))
        print("  top landings: " + ", ".join(
            f"{r['landingPagePlusQueryString']} {r['sessions']}" for r in sorted(ga["landing"], key=lambda r: -r["sessions"])[:8]
        ))

    bing = _get(src, "bing", "data")
    if bing:
        print("\n## Bing (28 days)")
        for k in ("Clicks", "Impressions"):
            print(f"  {k:12} {_delta(bing['totals_28d'][k], _get(prev, 'sources', 'bing', 'data', 'totals_28d', k))}")
        if bing["crawl"]:
            last = bing["crawl"][-1]
            print(
                f"  crawl {last['Date']}: crawled {last.get('CrawledPages')}, in index {last.get('InIndex')}, errors {last.get('CrawlErrors')}"
            )

    cf = _get(src, "cloudflare", "data")
    if cf:
        print("\n## Crawlers (7 days, IP-checked)")
        for fam, c in sorted(cf["crawlers"].items(), key=lambda kv: -(kv[1]["verified"] + kv[1]["unverifiable"])):
            print(
                f"  {fam:18} verified {c['verified']:>4}  unverifiable {c['unverifiable']:>4}  impostor {c['impostor']:>4}"
                + "  " + ", ".join(f"{t} {n}" for t, n in sorted(c["types"].items(), key=lambda kv: -kv[1])[:4])
            )
        if cf["crawl_days_missing"]:
            print(f"  days not read: {', '.join(sorted(cf['crawl_days_missing']))} (see the snapshot for why)")
        if cf["range_errors"]:
            print(f"  IP lists that did not load: {', '.join(sorted(cf['range_errors']))}")
        if cf["zone_daily"]:
            print(f"  zone requests/day (last): {cf['zone_daily'][-1]}")

    wa = _get(src, "web_analytics", "data")
    if wa:
        print("\n## Every visitor (Web Analytics, 28 days)")
        for k in ("pageloads", "visits"):
            print(f"  {k:12} {_delta(wa['totals'][k], _get(prev, 'sources', 'web_analytics', 'data', 'totals', k))}")
        print(
            "  referrers: " + ", ".join(f"{r['refererHost'] or '(direct)'} {r['visits']}" for r in wa["referers"][:10])
        )
        print("  top pages: " + ", ".join(f"{r['requestPath']} {r['pageloads']}" for r in wa["paths"][:8]))
        bots = sum(r["pageloads"] for r in wa.get("automated", []))
        if bots:
            print(f"  headless browsers, not counted above: {bots} page loads")
        if wa.get("sampled_days"):
            print(f"  sampled by Cloudflare (estimates): {', '.join(sorted(wa['sampled_days']))}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--compare", type=int, default=7, help="compare with the snapshot this many days back")
    ap.add_argument("--skip", nargs="*", default=[], choices=list(FETCHERS), help="sources to leave out")
    ap.add_argument("--json", action="store_true", help="print the snapshot instead of the digest")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    today = datetime.now(UTC).date()
    results = {name: fn() for name, fn in FETCHERS.items() if name not in args.skip}
    snap = {
        "date": today.isoformat(),
        "fetched_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "sources": {name: r.as_dict() for name, r in results.items()},
    }
    SIGNALS.mkdir(parents=True, exist_ok=True)
    snapshot_path(today).write_text(json.dumps(snap, indent=1, default=str) + "\n", encoding="utf-8")
    if results.get("cloudflare") and results["cloudflare"].ok:
        ledger = json.loads(CRAWL.read_text(encoding="utf-8")) if CRAWL.exists() else None
        CRAWL.write_text(json.dumps(merge_crawl(results["cloudflare"].data, ledger), indent=1) + "\n", encoding="utf-8")

    prev = nearest_before(today - timedelta(days=args.compare))
    if args.json:
        print(json.dumps(snap, indent=1, default=str))
    else:
        digest(snap, prev)
        print(f"\nsnapshot: tools/seo/data/signals/{today.isoformat()}.json")

    if not any(results.get(s) and results[s].ok for s in GROUND_TRUTH):
        print("\nBLIND RUN: no ground-truth source answered (Search Console, Bing, Web Analytics, GA4).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
