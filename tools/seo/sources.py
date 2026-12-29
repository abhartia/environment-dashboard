"""Every outside source the SEO routine reads, behind one result type (ported from gigabiome's tools/seo).

Each fetch returns a `SourceResult`. A source is `ok`, `unconfigured` (its credential or setting is missing:
README.md says how to add it) or `error` (it was configured and the call failed). A source that did not answer is
never a zero: the digest prints it as missing, and the growth report leaves a gap.

Secrets come from Secret Manager at the moment they are used, never from a file in the repo. The repo is public, so
it names no Google Cloud project: `ENVDASH_SECRETS_PROJECT` says which one holds the secrets, and the routine's own
prompt sets it.

Sources, and the question each one answers:

  search_console   what Google shows us for, and what it has taken (performance, sitemaps)
  index_coverage   Google's verdict on every sitemap URL (URL Inspection)
  ga4              what visitors who allow analytics read: engaged sessions, views opened, referrers, AI assistants
  bing             the same as search_console for Bing, also the index behind Copilot, DuckDuckGo and ChatGPT search
  cloudflare       requests, and which crawlers fetched what, IP-checked against each crawler's published ranges
  web_analytics    every visitor's page loads, from the cookieless Cloudflare Web Analytics beacon
"""

from __future__ import annotations

import base64
import ipaddress
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any
from urllib.parse import parse_qsl, quote, urlencode, urlsplit

import requests

SITE = "https://environmentdashboard.org"
HOST = "environmentdashboard.org"
GSC_PROPERTY = "sc-domain:environmentdashboard.org"
BING_SITE = "https://environmentdashboard.org/"

KEY_BING = "bing-webmaster-api-key"  # the owner's whole Bing account
# Account Analytics read and Zone Analytics read on environmentdashboard.org.
KEY_CLOUDFLARE = "cloudflare-api-token-envdash-analytics"
# Search Console and GA4 are read as this account by impersonation; it has no key. The signed-in user needs
# Service Account Token Creator on it.
READER_NAME = "seo-reader"

GSC_SCOPE = "https://www.googleapis.com/auth/webmasters.readonly"
GA_SCOPE = "https://www.googleapis.com/auth/analytics.readonly"
CLOUD_SCOPE = "https://www.googleapis.com/auth/cloud-platform"
TIMEOUT = 60
INSPECT_WORKERS = 24  # URL Inspection: about 6 s a call server-side, 600 calls a minute allowed

CHAPTERS = ("emissions", "energy", "air", "heat", "oceans", "people", "food", "action", "zero")

# Hosts whose referrals are an AI assistant sending a reader. Matched on the referring host GA4 or Cloudflare reports.
AI_REFERRERS = {
    "chatgpt.com": "ChatGPT",
    "chat.openai.com": "ChatGPT",
    "perplexity.ai": "Perplexity",
    "www.perplexity.ai": "Perplexity",
    "claude.ai": "Claude",
    "gemini.google.com": "Gemini",
    "copilot.microsoft.com": "Copilot",
    "www.bing.com/chat": "Copilot",
    "chat.deepseek.com": "DeepSeek",
    "you.com": "You.com",
    "kagi.com": "Kagi",
}


@dataclass
class SourceResult:
    name: str
    status: str  # ok | unconfigured | error
    reason: str | None = None
    data: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status == "ok"

    def as_dict(self) -> dict[str, Any]:
        return {"status": self.status, "reason": self.reason, **({"data": self.data} if self.ok else {})}


class Unconfigured(Exception):
    """A credential or setting is missing: not in Secret Manager, nobody signed in, or no project named."""


def secrets_project() -> str:
    project = os.environ.get("ENVDASH_SECRETS_PROJECT", "").strip()
    if not project:
        raise Unconfigured("ENVDASH_SECRETS_PROJECT is not set (the Google Cloud project holding the routine's secrets)")
    return project


def reader_account() -> str:
    return f"{READER_NAME}@{secrets_project()}.iam.gserviceaccount.com"


def _owner_credentials():
    """gcloud's application default credentials: `gcloud auth application-default login`."""
    import google.auth
    from google.auth.exceptions import DefaultCredentialsError

    try:
        creds, _ = google.auth.default(scopes=[CLOUD_SCOPE], quota_project_id=secrets_project())
    except DefaultCredentialsError as e:
        raise Unconfigured("no application default credentials: run `gcloud auth application-default login`") from e
    return creds


def secret(name: str) -> str:
    """The latest version of a Secret Manager secret. Raises Unconfigured when the secret does not exist."""
    from google.auth.transport.requests import AuthorizedSession

    project = secrets_project()
    url = f"https://secretmanager.googleapis.com/v1/projects/{project}/secrets/{name}/versions/latest:access"
    r = AuthorizedSession(_owner_credentials()).get(url, timeout=TIMEOUT)
    if r.status_code == 404:
        raise Unconfigured(f"secret '{name}' not found in the secrets project")
    if not r.ok:
        raise RuntimeError(f"secret read of '{name}' failed: HTTP {r.status_code} {r.text[:200]}")
    return base64.b64decode(r.json()["payload"]["data"]).decode().strip()


def _run(name: str, fn) -> SourceResult:
    try:
        return SourceResult(name, "ok", data=fn())
    except Unconfigured as e:
        return SourceResult(name, "unconfigured", str(e))
    except Exception as e:  # noqa: BLE001 - a failed source is recorded, never fatal to the run
        return SourceResult(name, "error", f"{type(e).__name__}: {e}"[:600])


def window(days: int, lag: int = 0) -> tuple[date, date]:
    end = datetime.now(UTC).date() - timedelta(days=lag)
    return end - timedelta(days=days - 1), end


def sitemap_urls(sitemap_xml: str) -> list[dict[str, str | None]]:
    return [
        {
            "loc": re.search(r"<loc>([^<]+)</loc>", m).group(1),
            "lastmod": (re.search(r"<lastmod>([^<]+)</lastmod>", m) or [None, None])[1],
        }
        for m in re.findall(r"<url>(.*?)</url>", sitemap_xml, re.S)
    ]


def live_sitemap() -> list[dict[str, str | None]]:
    r = requests.get(f"{SITE}/sitemap.xml", timeout=TIMEOUT)
    r.raise_for_status()
    return sitemap_urls(r.text)


def page_type(url_or_path: str) -> str:
    """Coarse page type, so index rates, crawls and visits are read per type rather than pooled.

    A dashboard view (`/energy?v=ev`) is its chapter's page with a query: `chapter-view`, so drill-downs read apart
    from chapter openings."""
    parts = urlsplit(url_or_path if "://" in url_or_path else f"https://x{url_or_path}")
    path = parts.path.rstrip("/") or "/"
    if path == "/":
        return "home-view" if "v=" in parts.query else "home"
    first = path.split("/")[1]
    if first in CHAPTERS and path.count("/") == 1:
        return "chapter-view" if "v=" in parts.query else "chapter"
    if path.startswith("/data/v1/"):
        return "download"
    if path in ("/data", "/sources"):
        return "hub"
    if path == "/events":
        return "feed"
    if first == "data":
        return "dataset"
    if first == "sources":
        return "source"
    if first == "og":
        return "og-image"
    if path in ("/about", "/methods", "/corrections", "/privacy", "/accessibility", "/status"):
        return "reference"
    if path in ("/llms.txt", "/robots.txt", "/sitemap.xml"):
        return "discovery"
    return "other"


def ai_assistant(referrer_host: str | None) -> str | None:
    host = (referrer_host or "").lower().removeprefix("https://").removeprefix("http://").split("/")[0]
    return AI_REFERRERS.get(host) or AI_REFERRERS.get(host.removeprefix("www."))


# --- Google (Search Console, GA4) ---------------------------------------------------------------------------


def _google_session(scope: str = GSC_SCOPE):
    """Every Google call here is a read, POSTs included (searchAnalytics/query, urlInspection, runReport), so all
    are safe to retry. gigabiome lost a whole source to one read timeout among twenty URL Inspection calls."""
    from google.auth import impersonated_credentials
    from google.auth.transport.requests import AuthorizedSession
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry

    creds = impersonated_credentials.Credentials(
        source_credentials=_owner_credentials(), target_principal=reader_account(), target_scopes=[scope]
    )
    session = AuthorizedSession(creds)
    retry = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET", "POST"}),
        raise_on_status=False,
    )
    session.mount("https://", HTTPAdapter(max_retries=retry))
    return session


def _gsc_query(session, start: date, end: date, dimensions: list[str], row_limit: int = 1000) -> list[dict]:
    url = (
        f"https://searchconsole.googleapis.com/webmasters/v3/sites/{quote(GSC_PROPERTY, safe='')}/searchAnalytics/query"
    )
    body = {
        "startDate": start.isoformat(),
        "endDate": end.isoformat(),
        "dimensions": dimensions,
        "rowLimit": row_limit,
        "dataState": "all",
    }
    r = session.post(url, json=body, timeout=TIMEOUT)
    r.raise_for_status()
    return [
        {
            **dict(zip(dimensions, row["keys"], strict=True)),
            **{k: row[k] for k in ("clicks", "impressions", "ctr", "position")},
        }
        for row in r.json().get("rows", [])
    ]


def fetch_search_console(days: int = 28) -> SourceResult:
    """Performance for the window. Totals come from the `date` breakdown: the query breakdown omits the anonymised
    long tail, so summing it undercounts (simmerlist's digest did, until 2026-08-20)."""

    def run():
        session = _google_session()
        start, end = window(days)
        by_date = _gsc_query(session, start, end, ["date"])
        return {
            "window": {"start": start.isoformat(), "end": end.isoformat()},
            "totals": {
                "clicks": sum(r["clicks"] for r in by_date),
                "impressions": sum(r["impressions"] for r in by_date),
            },
            "by_date": by_date,
            "queries": _gsc_query(session, start, end, ["query"]),
            "pages": _gsc_query(session, start, end, ["page"]),
            "query_page": _gsc_query(session, start, end, ["query", "page"], 5000),
            "countries": _gsc_query(session, start, end, ["country"], 60),
            "devices": _gsc_query(session, start, end, ["device"], 10),
        }

    return _run("search_console", run)


def fetch_index_coverage() -> SourceResult:
    """Google's verdict on every sitemap URL (URL Inspection), plus its copy of the sitemap.

    Impressions only describe pages already indexed, so a page Google declined is invisible to them; this is the
    only source that sees it. The sitemap (a few hundred URLs) is inspected whole, well inside the 2,000-a-day quota.
    Ignore the Sitemaps API's `indexed` count (wadecv found it 0 for sitemaps whose URLs Inspection called indexed).
    Its `lastDownloaded` is the useful field: a sitemap Google last read before our newest <lastmod> is one it has
    not seen yet.
    """

    def run():
        session = _google_session()
        r = session.get(
            f"https://searchconsole.googleapis.com/webmasters/v3/sites/{quote(GSC_PROPERTY, safe='')}/sitemaps",
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        sitemaps = [
            {k: s.get(k) for k in ("path", "lastSubmitted", "lastDownloaded", "isPending", "errors", "warnings")}
            | {"submitted": sum(int(c.get("submitted", 0)) for c in s.get("contents", []))}
            for s in r.json().get("sitemap", [])
        ]
        local = threading.local()

        def inspect(entry: dict) -> dict:
            # A session per worker thread: requests sessions and credential refresh are not safe to share.
            if not hasattr(local, "session"):
                local.session = _google_session()
            res = local.session.post(
                "https://searchconsole.googleapis.com/v1/urlInspection/index:inspect",
                json={"inspectionUrl": entry["loc"], "siteUrl": GSC_PROPERTY},
                timeout=TIMEOUT,
            )
            res.raise_for_status()
            idx = res.json()["inspectionResult"].get("indexStatusResult", {})
            return {
                "url": entry["loc"],
                "type": page_type(entry["loc"]),
                "lastmod": entry["lastmod"],
                "coverage": idx.get("coverageState"),
                "verdict": idx.get("verdict"),
                "last_crawl": idx.get("lastCrawlTime"),
                "google_canonical": idx.get("googleCanonical"),
                "robots": idx.get("robotsTxtState"),
                "indexing": idx.get("indexingState"),
                "fetch": idx.get("pageFetchState"),
            }

        # Google answers each inspection in about 6 s (measured 2026-11-30: r.elapsed 6.2 s per call, while the
        # Sites endpoint on the same session answers in 0.06 s). One at a time, 343 URLs took 35 minutes, longer
        # than the routine's tool timeouts, so the run looked hung. The quota is 600 a minute: 24 workers (about 240 a minute) stay well
        # inside it. map() keeps sitemap order.
        with ThreadPoolExecutor(max_workers=INSPECT_WORKERS) as pool:
            urls = list(pool.map(inspect, live_sitemap()))
        return {"sitemaps": sitemaps, "urls": urls}

    return _run("index_coverage", run)


def ga4_property(session) -> str:
    """The GA4 property whose web stream serves this site, found through the Admin API rather than configured: the
    reader account sees only properties it was added to, and exactly one of them must stream this host."""
    r = session.get("https://analyticsadmin.googleapis.com/v1beta/accountSummaries", timeout=TIMEOUT)
    r.raise_for_status()
    found = []
    for account in r.json().get("accountSummaries", []):
        for prop in account.get("propertySummaries", []):
            s = session.get(f"https://analyticsadmin.googleapis.com/v1beta/{prop['property']}/dataStreams", timeout=TIMEOUT)
            s.raise_for_status()
            for stream in s.json().get("dataStreams", []):
                uri = stream.get("webStreamData", {}).get("defaultUri", "")
                if urlsplit(uri if "://" in uri else f"https://{uri}").hostname == HOST:
                    found.append(prop["property"])
    if not found:
        raise Unconfigured(f"no GA4 property the reader can see streams {HOST}: add {READER_NAME} as a Viewer")
    if len(set(found)) > 1:
        raise RuntimeError(f"more than one GA4 property streams {HOST}: {sorted(set(found))}")
    return found[0]


GA4_HOST_FILTER = {"filter": {"fieldName": "hostName", "stringFilter": {"matchType": "EXACT", "value": HOST}}}

# name -> (dimensions, metrics, row limit). Every report is filtered to the production host, so a preview or a local
# build that ever loaded the tag cannot leak in (wadecv's 2026-09 lesson). 25,000 rows: truncation hid simmerlist's
# one-session search arrivals.
GA4_REPORTS: dict[str, tuple[list[str], list[str], int]] = {
    "daily": (["date"], ["sessions", "engagedSessions", "activeUsers", "newUsers", "screenPageViews",
                         "userEngagementDuration"], 100),
    "daily_channel": (["date", "sessionDefaultChannelGroup"], ["sessions", "engagedSessions"], 2000),
    "landing": (["landingPagePlusQueryString"], ["sessions", "engagedSessions", "userEngagementDuration"], 25000),
    # No activeUsers: rows that differ only by a dropped parameter are added up, and people cannot be.
    "views": (["pagePathPlusQueryString"], ["screenPageViews", "userEngagementDuration"], 25000),
    "source": (["sessionSource", "sessionMedium"], ["sessions", "engagedSessions"], 25000),
    "source_landing": (["sessionSource", "landingPagePlusQueryString"], ["sessions", "engagedSessions"], 25000),
    "country": (["country"], ["sessions", "engagedSessions"], 300),
    "events": (["eventName"], ["eventCount"], 200),
}


# The address parameters a snapshot may keep: the site's own, and the words readers and assistants add when they guess
# at a data page's address ("?country=NOR"), which say what they were looking for. Snapshots are committed to a public
# repo, and any other parameter can carry an identifier: Facebook's fbclid is one per click, and a session token
# arrived the same way (found 2026-12-27).
PUBLIC_PARAMS = frozenset(
    {"v", "mode", "p", "s", "m", "c", "r", "e"}
    | {"country", "countries", "area", "entity", "geo", "animal", "metric", "year", "years"}
    | {"format", "output", "raw", "download", "layout", "chart-type"}
)


def public_path(path: str) -> str:
    """A path as GA4 reports it, with only PUBLIC_PARAMS left in its query. "(not set)" stays as it is."""
    base, _, query = path.partition("?")
    kept = [(k, v) for k, v in parse_qsl(query, keep_blank_values=True) if k in PUBLIC_PARAMS]
    return f"{base}?{urlencode(kept, safe=',;')}" if kept else base


def public_rows(rows: list[dict], dims: list[str]) -> list[dict]:
    """Rows with public_path applied to their path; rows that become the same page are added up."""
    out: dict[tuple, dict] = {}
    for row in rows:
        rec = {k: public_path(v) if k.endswith("PlusQueryString") else v for k, v in row.items()}
        seen = out.setdefault(tuple(rec[d] for d in dims), rec)
        if seen is not rec:
            for k in rec.keys() - set(dims):
                seen[k] += rec[k]
    return list(out.values())


def _ga4_rows(body: dict, dims: list[str], metrics: list[str]) -> list[dict]:
    out = []
    for row in body.get("rows", []):
        rec: dict[str, Any] = dict(zip(dims, (v["value"] for v in row["dimensionValues"]), strict=True))
        for name, v in zip(metrics, row["metricValues"], strict=True):
            num = float(v["value"])
            rec[name] = int(num) if num.is_integer() else num
        if "date" in rec:
            d = rec["date"]
            rec["date"] = f"{d[:4]}-{d[4:6]}-{d[6:]}"
        out.append(rec)
    return out


def fetch_ga4(days: int = 28) -> SourceResult:
    """GA4 Data API, read as the reader account. Counts only the visitors who allowed analytics, so it is a sample
    of readers with engagement detail; Web Analytics is the count of everyone."""

    def run():
        session = _google_session(GA_SCOPE)
        prop = ga4_property(session)
        start, end = window(days)
        out: dict[str, Any] = {"property": prop, "window": {"start": start.isoformat(), "end": end.isoformat()}}
        for name, (dims, metrics, limit) in GA4_REPORTS.items():
            r = session.post(
                f"https://analyticsdata.googleapis.com/v1beta/{prop}:runReport",
                json={
                    "dateRanges": [{"startDate": start.isoformat(), "endDate": end.isoformat()}],
                    "dimensions": [{"name": d} for d in dims],
                    "metrics": [{"name": m} for m in metrics],
                    "dimensionFilter": GA4_HOST_FILTER,
                    "limit": limit,
                    "keepEmptyRows": False,
                },
                timeout=TIMEOUT,
            )
            if r.status_code >= 400:
                raise RuntimeError(f"{name}: HTTP {r.status_code} {r.text[:300]}")
            out[name] = public_rows(_ga4_rows(r.json(), dims, metrics), dims)
        out["totals"] = {
            k: sum(row[k] for row in out["daily"]) for k in ("sessions", "engagedSessions", "screenPageViews")
        }
        out["ai_assistants"] = summarize_ai(out["source"])
        return out

    return _run("ga4", run)


def summarize_ai(source_rows: list[dict]) -> dict[str, dict[str, int]]:
    """Sessions an AI assistant referred, per assistant."""
    acc: dict[str, dict[str, int]] = {}
    for row in source_rows:
        name = ai_assistant(row.get("sessionSource"))
        if name:
            a = acc.setdefault(name, {"sessions": 0, "engagedSessions": 0})
            a["sessions"] += row["sessions"]
            a["engagedSessions"] += row["engagedSessions"]
    return dict(sorted(acc.items(), key=lambda kv: -kv[1]["sessions"]))


# --- Bing Webmaster Tools -----------------------------------------------------------------------------------


def _bing_date(value: str) -> str:
    """'/Date(1727654400000-0700)/' -> '2026-09-30'. The offset is the API's, the epoch is UTC."""
    ms = int(re.match(r"/Date\((-?\d+)", value).group(1))
    return datetime.fromtimestamp(ms / 1000, UTC).date().isoformat()


def fetch_bing() -> SourceResult:
    def run():
        key = secret(KEY_BING)

        def call(method: str) -> list[dict]:
            r = requests.get(
                f"https://ssl.bing.com/webmaster/api.svc/json/{method}",
                params={"siteUrl": BING_SITE, "apikey": key},
                timeout=TIMEOUT,
            )
            if r.status_code >= 400:  # the body names the problem; the key never appears in it
                raise RuntimeError(f"{method}: HTTP {r.status_code} {r.text[:200]}")
            rows = r.json().get("d") or []
            return [
                {**{k: v for k, v in row.items() if k != "__type"}, "Date": _bing_date(row["Date"])} for row in rows
            ]

        traffic = call("GetRankAndTrafficStats")
        return {
            "totals_28d": {
                k: sum(r[k] for r in traffic if r["Date"] >= window(28)[0].isoformat())
                for k in ("Clicks", "Impressions")
            },
            "by_date": traffic,
            "queries": call("GetQueryStats"),
            "pages": call("GetPageStats"),
            "crawl": call("GetCrawlStats"),
        }

    return _run("bing", run)


# --- Cloudflare ---------------------------------------------------------------------------------------------

# Crawlers we care about, by UA token, and where each publishes the IP ranges that prove a hit is really it. A UA is
# a claim, not an identity: wadecv found most of its "Googlebot" and "GPTBot" rows were its own verification crawls
# and a credential scanner wearing those names. A family with no published list is `unverifiable`, never verified.
CRAWLERS: dict[str, tuple[str, str | None]] = {
    "Googlebot": (r"Googlebot/2\.1", "https://developers.google.com/static/search/apis/ipranges/googlebot.json"),
    "bingbot": (r"bingbot/", "https://www.bing.com/toolbox/bingbot.json"),
    "GPTBot": (r"GPTBot/", "https://openai.com/gptbot.json"),
    "OAI-SearchBot": (r"OAI-SearchBot/", "https://openai.com/searchbot.json"),
    "ChatGPT-User": (r"ChatGPT-User/", "https://openai.com/chatgpt-user.json"),
    "PerplexityBot": (r"PerplexityBot/", "https://www.perplexity.com/perplexitybot.json"),
    "Perplexity-User": (r"Perplexity-User/", "https://www.perplexity.com/perplexity-user.json"),
    "ClaudeBot": (r"ClaudeBot/", None),
    "Claude-User": (r"Claude-User/", None),
    "Claude-SearchBot": (r"Claude-SearchBot/", None),
    "Applebot": (r"Applebot/", "https://search.developer.apple.com/applebot.json"),
    "DuckDuckBot": (r"DuckDuckBot/", None),
    "YandexBot": (r"YandexBot/", None),
    "CCBot": (r"CCBot/", None),
    "Amazonbot": (r"Amazonbot/", None),
    "meta-externalagent": (r"meta-externalagent/", None),
}


def _ranges(url: str) -> list[ipaddress.IPv4Network | ipaddress.IPv6Network]:
    r = requests.get(url, timeout=TIMEOUT)
    r.raise_for_status()
    return [
        ipaddress.ip_network(p.get("ipv4Prefix") or p.get("ipv6Prefix"))
        for p in r.json().get("prefixes", [])
        if p.get("ipv4Prefix") or p.get("ipv6Prefix")
    ]


def _graphql(token: str, query: str, variables: dict, attempts: int = 3) -> dict:
    """One analytics query. Cloudflare answers "unable to execute query, please try again later" now and then (HTTP
    200, so a session retry never sees it). Retry that answer only; every other error is raised."""
    for attempt in range(attempts):
        r = requests.post(
            "https://api.cloudflare.com/client/v4/graphql",
            headers={"Authorization": f"Bearer {token}"},
            json={"query": query, "variables": variables},
            timeout=TIMEOUT,
        )
        r.raise_for_status()
        body = r.json()
        if not body.get("errors"):
            return body["data"]
        message = "; ".join(e.get("message", "?") for e in body["errors"])[:400]
        if "try again later" not in message or attempt == attempts - 1:
            raise RuntimeError(message)
        time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


def _cf_get(token: str, path: str, **params) -> list[dict]:
    r = requests.get(
        f"https://api.cloudflare.com/client/v4/{path}",
        params=params,
        headers={"Authorization": f"Bearer {token}"},
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return r.json()["result"]


def _zone(token: str) -> dict:
    zones = _cf_get(token, "zones", name=HOST)
    if not zones:
        raise RuntimeError(f"token cannot see the {HOST} zone")
    return zones[0]


ZONE_DAILY = """
query ($zone: String!, $start: Date!, $end: Date!) {
  viewer { zones(filter: {zoneTag: $zone}) {
    httpRequests1dGroups(limit: 100, filter: {date_geq: $start, date_leq: $end}, orderBy: [date_ASC]) {
      dimensions { date } sum { requests pageViews cachedRequests threats } uniq { uniques }
    } } } }"""

ZONE_REQUESTS = """
query ($zone: String!, $start: Time!, $end: Time!, $host: String!) {
  viewer { zones(filter: {zoneTag: $zone}) {
    httpRequestsAdaptiveGroups(limit: 10000, filter: {datetime_geq: $start, datetime_lt: $end, clientRequestHTTPHost: $host}) {
      count dimensions { date userAgent clientIP clientRequestPath edgeResponseStatus }
    } } } }"""


def fetch_cloudflare(days: int = 7) -> SourceResult:
    """Zone traffic per day, and crawler fetches IP-checked per family.

    The request log is read one day at a time, because the free plan keeps only a few days of it: a day not pulled
    within that retention is gone. Each day's failure is recorded on its own.
    """

    def run():
        token = secret(KEY_CLOUDFLARE)
        zone = _zone(token)["id"]
        start, end = window(days)
        daily = _graphql(token, ZONE_DAILY, {"zone": zone, "start": start.isoformat(), "end": end.isoformat()})
        daily_rows = [
            {"date": g["dimensions"]["date"], **g["sum"], "uniques": g["uniq"]["uniques"]}
            for g in daily["viewer"]["zones"][0]["httpRequests1dGroups"]
        ]

        ranges: dict[str, list] = {}
        range_errors: dict[str, str] = {}
        for family, (_, url) in CRAWLERS.items():
            if url:
                try:
                    ranges[family] = _ranges(url)
                except Exception as e:  # noqa: BLE001
                    range_errors[family] = f"{type(e).__name__}: {e}"[:200]

        crawl: dict[str, dict] = {}
        day_errors: dict[str, str] = {}
        for i in range(days):
            day = start + timedelta(days=i)
            lo = datetime.combine(day, datetime.min.time(), UTC)
            hi = min(lo + timedelta(days=1), datetime.now(UTC))
            try:
                groups = _graphql(
                    token,
                    ZONE_REQUESTS,
                    {
                        "zone": zone,
                        "host": HOST,
                        "start": lo.isoformat().replace("+00:00", "Z"),
                        "end": hi.isoformat().replace("+00:00", "Z"),
                    },
                )["viewer"]["zones"][0]["httpRequestsAdaptiveGroups"]
            except Exception as e:  # noqa: BLE001
                day_errors[day.isoformat()] = f"{type(e).__name__}: {e}"[:300]
                continue
            for g in groups:
                d = g["dimensions"]
                family = next((f for f, (pat, _) in CRAWLERS.items() if re.search(pat, d["userAgent"] or "")), None)
                if family is None:
                    continue
                if family in ranges:
                    ip = ipaddress.ip_address(d["clientIP"])
                    status = "verified" if any(ip in net for net in ranges[family]) else "impostor"
                else:  # no published list, or it did not load today (range_errors): not proof either way
                    status = "unverifiable"
                fam = crawl.setdefault(
                    family, {"verified": 0, "impostor": 0, "unverifiable": 0, "by_date": {}, "paths": {}, "types": {}}
                )
                fam[status] += g["count"]
                if status != "impostor":
                    fam["by_date"][d["date"]] = fam["by_date"].get(d["date"], 0) + g["count"]
                    key = f"{d['clientRequestPath']} {d['edgeResponseStatus']}"
                    fam["paths"][key] = fam["paths"].get(key, 0) + g["count"]
                    kind = page_type(d["clientRequestPath"] or "/")
                    fam["types"][kind] = fam["types"].get(kind, 0) + g["count"]
        return {
            "zone_daily": daily_rows,
            "crawlers": crawl,
            "crawl_days_missing": day_errors,
            "range_errors": range_errors,
        }

    return _run("cloudflare", run)


# One day per query. Cloudflare picks a sample rate per query from the range it covers (gigabiome: a 28-day query came
# back at sampleInterval 10 where one-day queries were exact), and downsamples days as they age. A day with no rows
# carries no sampleInterval, so `day` reads the account's rate for that date: above 1, our zero is an estimate.
RUM = """
query ($account: String!, $day: Date!, $host: String!) {
  viewer { accounts(filter: {accountTag: $account}) {
    rows: rumPageloadEventsAdaptiveGroups(limit: 10000, filter: {date: $day, requestHost: $host}) {
      count sum { visits } avg { sampleInterval } dimensions { requestPath refererHost countryName userAgentBrowser }
    }
    day: rumPageloadEventsAdaptiveGroups(limit: 1, filter: {date: $day}) { avg { sampleInterval } }
  } } }"""

# Cloudflare's browser label for page loads driven by a headless browser: renderers and scripts, not people.
AUTOMATED_BROWSERS = {"ChromeHeadless"}


def summarize_rum(rows_by_day: dict[str, list[dict]], day_intervals: dict[str, float] | None = None) -> dict[str, Any]:
    """People's page loads and visits by day, path, referrer and country; headless page loads counted apart.
    `day_intervals` is the account's sampleInterval per date: a day sampled there is an estimate even with no rows."""
    by_date, automated = [], []
    paths: dict[str, list[int]] = {}
    referers: dict[str, list[int]] = {}
    countries: dict[str, list[int]] = {}
    sampled: dict[str, float] = {}
    for day, rows in sorted(rows_by_day.items()):
        if ((day_intervals or {}).get(day) or 1) > 1:
            sampled[day] = day_intervals[day]
        people = [0, 0]
        bots = [0, 0]
        for g in rows:
            d, n, v = g["dimensions"], g["count"], g["sum"]["visits"]
            if (g["avg"]["sampleInterval"] or 1) > 1:
                sampled[day] = max(sampled.get(day, 1), g["avg"]["sampleInterval"])
            if d["userAgentBrowser"] in AUTOMATED_BROWSERS:
                bots[0] += n
                bots[1] += v
                continue
            people[0] += n
            people[1] += v
            for table, key in ((paths, d["requestPath"]), (referers, d["refererHost"]), (countries, d["countryName"])):
                acc = table.setdefault(key, [0, 0])
                acc[0] += n
                acc[1] += v
        by_date.append({"date": day, "pageloads": people[0], "visits": people[1]})
        automated.append({"date": day, "pageloads": bots[0], "visits": bots[1]})

    def flat(table, dim):
        return sorted(
            ({dim: k, "pageloads": n, "visits": v} for k, (n, v) in table.items()), key=lambda r: -r["pageloads"]
        )

    return {
        "totals": {"pageloads": sum(r["pageloads"] for r in by_date), "visits": sum(r["visits"] for r in by_date)},
        "by_date": by_date,
        "automated": automated,
        "paths": flat(paths, "requestPath"),
        "referers": flat(referers, "refererHost"),
        "countries": flat(countries, "countryName"),
        "sampled_days": sampled,
    }


def fetch_web_analytics(days: int = 28) -> SourceResult:
    """Every visitor's page loads from the cookieless Web Analytics beacon (no consent needed, so no one is missing)."""

    def run():
        token = secret(KEY_CLOUDFLARE)
        account = _zone(token)["account"]["id"]
        start, _ = window(days)
        rows_by_day, day_intervals = {}, {}
        for i in range(days):
            day = (start + timedelta(days=i)).isoformat()
            acct = _graphql(token, RUM, {"account": account, "day": day, "host": HOST})["viewer"]["accounts"][0]
            rows_by_day[day] = acct["rows"]
            day_intervals[day] = max((g["avg"]["sampleInterval"] or 1 for g in acct["day"]), default=1)
        return summarize_rum(rows_by_day, day_intervals)

    return _run("web_analytics", run)
