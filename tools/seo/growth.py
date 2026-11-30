#!/usr/bin/env python3
"""How growth is going, read off the snapshots `fetch_signals.py` has written. No network (ported from gigabiome).

    uv run --project tools/seo tools/seo/growth.py
    uv run --project tools/seo tools/seo/growth.py --days 28

Why this is separate from the digest: the digest prints 28-day rolling totals, and on a young site a rolling total
rises simply because the window is still filling (simmerlist read four rising totals in a row as growth when most of
it was the window). So this reads three clocks and says which:

  * Arrivals per day: Search Console, Bing, Web Analytics (every visitor) and GA4 (visitors who allow analytics).
    The newest snapshot's statement of a date wins, because sources restate recent days as data settles. The last 7
    days against the 7 before is the first honest statement of growth.
  * Understanding: engaged sessions, readers sent by AI assistants, and dashboard views opened beyond the first
    screen. The site exists to raise understanding, so a visit that opens one chart and leaves is not yet the point.
  * Leading indicators: verified crawler fetches and Google's index state per page type. They move weeks before
    impressions, which is how a flat impression count can still be a good week.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sources import CRAWLERS, ai_assistant  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"
BLOCKS = "▁▂▃▄▅▆▇█"


def snapshots() -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted((DATA / "signals").glob("*.json"))]


def daily(snaps: list[dict], source: str, rows_key: str, date_key: str, value_key: str, pred=None) -> dict[str, float]:
    """A per-day series, the newest snapshot's statement of each date winning, except that a sampled statement never
    replaces an exact one: Cloudflare downsamples Web Analytics days as they age."""
    series: dict[str, float] = {}
    exact: set[str] = set()
    for snap in snaps:  # oldest first, so later snapshots overwrite
        res = snap["sources"].get(source, {})
        if res.get("status") != "ok":
            continue
        sampled = set(res["data"].get("sampled_days", {}))
        fresh: dict[str, float] = {}
        for row in res["data"].get(rows_key, []):
            if pred and not pred(row):
                continue
            d = str(row[date_key])[:10]
            fresh[d] = fresh.get(d, 0) + (row.get(value_key) or 0)
        for d, v in fresh.items():
            if d in sampled and d in exact:
                continue
            series[d] = v
            if d not in sampled:
                exact.add(d)
    return series


def spark(values: list[float | None]) -> str:
    known = [v for v in values if v is not None]
    top = max(known) if known else 0
    return "".join(
        " " if v is None else BLOCKS[0] if top == 0 else BLOCKS[min(7, int(v / top * 7.999))] for v in values
    )


def line(name: str, series: dict[str, float], days: list[str], covered: set[str] | None = None) -> str:
    """Days the source did not cover print as gaps, never as zeros."""
    vals = [series.get(d, 0 if covered is None or d in covered else None) for d in days]
    last7 = [v for v in vals[-7:] if v is not None]
    prev7 = [v for v in vals[-14:-7] if v is not None]
    if not last7 and not prev7:
        return f"  {name:30} {spark(vals)}  missing: no snapshot covers these days"
    a, b = sum(last7), sum(prev7)
    wow = "n/a" if not prev7 or not last7 else (f"{(a - b) / b:+.0%}" if b else ("+∞" if a else "flat"))
    shown_a = f"{a:>6g}" if last7 else f"{'—':>6}"
    shown_b = f"{b:>6g}" if prev7 else f"{'—':>6}"
    return f"  {name:30} {spark(vals)}  last 7d {shown_a}  prev 7d {shown_b}  {wow}"


def covered_days(snaps: list[dict], source: str, days_back: int) -> set[str]:
    """Days inside some snapshot's window for a source that answered."""
    out: set[str] = set()
    for snap in snaps:
        if snap["sources"].get(source, {}).get("status") == "ok":
            end = date.fromisoformat(snap["date"])
            out |= {(end - timedelta(days=i)).isoformat() for i in range(days_back)}
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--days", type=int, default=28)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # the sparklines are not in Windows' cp1252 console encoding
    snaps = snapshots()
    if not snaps:
        print("No snapshots yet: run fetch_signals.py first.")
        return 1
    today = datetime.now(UTC).date()
    days = [(today - timedelta(days=args.days - 1 - i)).isoformat() for i in range(args.days)]
    print(f"# Growth, per day, {days[0]} to {days[-1]}  ({len(snaps)} snapshots; blank = source did not cover the day)")
    print(f"  {'':30} {days[0][5:]}{' ' * max(0, args.days - 10)}{days[-1][5:]}")

    print("\n## Arrivals (Search Console lags ~2 days: the last two days always look low)")
    gsc_cov = covered_days(snaps, "search_console", 28)
    print(line("Google clicks", daily(snaps, "search_console", "by_date", "date", "clicks"), days, gsc_cov))
    print(line("Google impressions", daily(snaps, "search_console", "by_date", "date", "impressions"), days, gsc_cov))
    bing_cov = covered_days(snaps, "bing", 180)
    print(line("Bing clicks", daily(snaps, "bing", "by_date", "Date", "Clicks"), days, bing_cov))
    print(line("Bing impressions", daily(snaps, "bing", "by_date", "Date", "Impressions"), days, bing_cov))
    wa_cov = covered_days(snaps, "web_analytics", 28)
    print(line("Visits, everyone (Web Analytics)", daily(snaps, "web_analytics", "by_date", "date", "visits"), days, wa_cov))

    print("\n## Understanding (GA4: only visitors who allow analytics)")
    ga_cov = covered_days(snaps, "ga4", 28)
    print(line("Sessions", daily(snaps, "ga4", "daily", "date", "sessions"), days, ga_cov))
    print(line("Engaged sessions", daily(snaps, "ga4", "daily", "date", "engagedSessions"), days, ga_cov))
    print(line("Organic search, engaged", daily(snaps, "ga4", "daily_channel", "date", "engagedSessions",
                                                 lambda r: r["sessionDefaultChannelGroup"] == "Organic Search"), days, ga_cov))
    latest_ga = next((s for s in reversed(snaps) if s["sources"].get("ga4", {}).get("status") == "ok"), None)
    if latest_ga:
        ga = latest_ga["sources"]["ga4"]["data"]
        ai = ga.get("ai_assistants", {})
        print("  AI assistants, 28 days: " + (", ".join(f"{n} {a['sessions']} ({a['engagedSessions']} engaged)"
                                                      for n, a in ai.items()) or "none"))
        views = sum(r["screenPageViews"] for r in ga["views"])
        drill = sum(r["screenPageViews"] for r in ga["views"] if "v=" in r["pagePathPlusQueryString"])
        sessions = ga["totals"]["sessions"]
        print(f"  dashboard views opened beyond a chapter's first screen, 28 days: {drill} of {views} page views"
              + (f", {drill / sessions:.2f} per session" if sessions else ""))
    wa_latest = next((s for s in reversed(snaps) if s["sources"].get("web_analytics", {}).get("status") == "ok"), None)
    if wa_latest:
        ai_wa = Counter()
        for r in wa_latest["sources"]["web_analytics"]["data"]["referers"]:
            name = ai_assistant(r["refererHost"])
            if name:
                ai_wa[name] += r["visits"]
        print("  AI assistants, every visitor (Web Analytics referrers, 28 days): "
              + (", ".join(f"{n} {v}" for n, v in ai_wa.most_common()) or "none"))

    print("\n## Leading indicators")
    crawl_path = DATA / "crawl.json"
    if crawl_path.exists():
        crawl = json.loads(crawl_path.read_text(encoding="utf-8"))
        pulled = set(crawl["pulled"])
        ranked = sorted(crawl["by_family"].items(), key=lambda kv: -sum(kv[1].values()))
        print("  IP-verified crawler fetches:")
        for family, series in ranked:
            if CRAWLERS[family][1]:
                print(line(f"{family} fetches", series, days, pulled))
        print("  user agent only, no published IP list (includes scanners wearing these names; not crawling):")
        for family, series in ranked:
            if not CRAWLERS[family][1]:
                print(line(f"{family} claims", series, days, pulled))
    else:
        print("  crawler fetches: no crawl ledger yet (needs the Cloudflare analytics token)")
    cov = [s for s in snaps if s["sources"].get("index_coverage", {}).get("status") == "ok"]
    if cov:
        print("  Google index state by page type, latest vs first snapshot:")
        for label, snap in (("first", cov[0]), ("latest", cov[-1])):
            by_type: dict[str, Counter] = {}
            for u in snap["sources"]["index_coverage"]["data"]["urls"]:
                by_type.setdefault(u["type"], Counter())["indexed" if u["verdict"] == "PASS" else "not"] += 1
            print(
                f"    {label:6} {snap['date']}: "
                + "; ".join(f"{t} {c['indexed']}/{c['indexed'] + c['not']}" for t, c in sorted(by_type.items()))
            )
    else:
        print("  index state: no URL Inspection snapshot yet (needs the Search Console reader account)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
