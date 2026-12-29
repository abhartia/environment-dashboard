"""Unit tests for the SEO tools' own logic. Inputs are the shapes the APIs document, not recorded site data."""

import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import fetch_signals  # noqa: E402
import growth  # noqa: E402
import sources  # noqa: E402
from sources import (  # noqa: E402
    _bing_date,
    _ga4_rows,
    ai_assistant,
    page_type,
    public_path,
    public_rows,
    sitemap_urls,
    summarize_ai,
    summarize_rum,
)


def test_sitemap_urls_reads_loc_and_lastmod():
    xml = (
        "<urlset><url><loc>https://environmentdashboard.org</loc><lastmod>2026-10-16</lastmod></url>"
        "<url><loc>https://environmentdashboard.org/about</loc></url></urlset>"
    )
    assert sitemap_urls(xml) == [
        {"loc": "https://environmentdashboard.org", "lastmod": "2026-10-16"},
        {"loc": "https://environmentdashboard.org/about", "lastmod": None},
    ]


def test_page_types():
    assert page_type("https://environmentdashboard.org") == "home"
    assert page_type("https://environmentdashboard.org/") == "home"
    assert page_type("/?v=warming") == "home-view"
    assert page_type("/energy") == "chapter"
    assert page_type("/energy?v=ev-NOR") == "chapter-view"
    assert page_type("/data/co2/noaa-gml/monthly-mlo") == "dataset"
    assert page_type("/data") == "hub"
    assert page_type("/events") == "feed"
    assert page_type("/events?e=x") == "feed"
    assert page_type("/data/v1/indicators/x.json") == "download"
    assert page_type("/sources/ember") == "source"
    assert page_type("/methods") == "reference"
    assert page_type("/og/home.png") == "og-image"


def test_ai_assistant_referrers():
    assert ai_assistant("chatgpt.com") == "ChatGPT"
    assert ai_assistant("www.perplexity.ai") == "Perplexity"
    assert ai_assistant("https://claude.ai/") == "Claude"
    assert ai_assistant("google.com") is None
    assert ai_assistant(None) is None


def test_summarize_ai_groups_sessions_by_assistant():
    rows = [
        {"sessionSource": "chatgpt.com", "sessionMedium": "referral", "sessions": 3, "engagedSessions": 2},
        {"sessionSource": "chat.openai.com", "sessionMedium": "referral", "sessions": 1, "engagedSessions": 1},
        {"sessionSource": "google", "sessionMedium": "organic", "sessions": 9, "engagedSessions": 5},
    ]
    assert summarize_ai(rows) == {"ChatGPT": {"sessions": 4, "engagedSessions": 3}}


def test_ga4_rows_read_dates_and_numbers():
    body = {"rows": [{"dimensionValues": [{"value": "20261128"}],
                      "metricValues": [{"value": "4"}, {"value": "12.5"}]}]}
    assert _ga4_rows(body, ["date"], ["sessions", "userEngagementDuration"]) == [
        {"date": "2026-11-28", "sessions": 4, "userEngagementDuration": 12.5}
    ]


def test_snapshots_keep_only_parameters_that_say_what_was_asked():
    assert public_path("/energy?v=ev-NOR&fbclid=abc") == "/energy?v=ev-NOR"
    assert public_path("/data/x?fbclid=abc") == "/data/x"
    assert public_path("/data/x?nstoken=abc&country=NO,TR") == "/data/x?country=NO,TR"
    assert public_path("/data/x") == "/data/x"
    assert public_path("(not set)") == "(not set)"


def test_pages_that_differ_only_by_a_dropped_parameter_are_added_up():
    path = "landingPagePlusQueryString"
    rows = [{path: "/data/x", "sessions": 5}, {path: "/", "sessions": 2}, {path: "/data/x?fbclid=a", "sessions": 1}]
    assert public_rows(rows, [path]) == [{path: "/data/x", "sessions": 6}, {path: "/", "sessions": 2}]


def test_secrets_project_must_be_named(monkeypatch):
    monkeypatch.delenv("ENVDASH_SECRETS_PROJECT", raising=False)
    assert sources._run("x", sources.secrets_project).status == "unconfigured"
    monkeypatch.setenv("ENVDASH_SECRETS_PROJECT", "p")
    assert sources.reader_account() == "seo-reader@p.iam.gserviceaccount.com"


def test_bing_dates_are_utc_days():
    assert _bing_date("/Date(1759190400000-0700)/") == "2025-09-30"


def test_days_a_source_did_not_cover_are_gaps_not_zeros():
    days = ["2026-10-01", "2026-10-02"]
    assert "missing" in growth.line("x", {}, days, covered=set())
    assert "last 7d      0" in growth.line("x", {}, days, covered=set(days))


def test_newest_snapshot_statement_of_a_day_wins():
    snaps = [
        {"sources": {"bing": {"status": "ok", "data": {"by_date": [{"Date": "2026-10-01", "Clicks": 1}]}}}},
        {"sources": {"bing": {"status": "ok", "data": {"by_date": [{"Date": "2026-10-01", "Clicks": 3}]}}}},
    ]
    assert growth.daily(snaps, "bing", "by_date", "Date", "Clicks") == {"2026-10-01": 3}


def test_a_sampled_restatement_does_not_replace_an_exact_day():
    def snap(visits, sampled):
        rows = [{"date": "2026-10-02", "visits": visits}, {"date": "2026-10-03", "visits": visits}]
        return {"sources": {"web_analytics": {"status": "ok", "data": {"by_date": rows, "sampled_days": sampled}}}}

    snaps = [snap(8, {}), snap(0, {"2026-10-02": 10})]
    assert growth.daily(snaps, "web_analytics", "by_date", "date", "visits") == {"2026-10-02": 8, "2026-10-03": 0}


def test_sitemap_path_ignores_origin():
    from seo_audit import sitemap_path

    assert sitemap_path("http://localhost:3201") == "/"
    assert sitemap_path("https://environmentdashboard.org") == "/"
    assert sitemap_path("http://localhost:3201/data/x") == sitemap_path("https://environmentdashboard.org/data/x")


def test_headless_page_loads_are_not_visitors():
    def row(path, ref, browser, n, v, interval=1):
        dims = {"requestPath": path, "refererHost": ref, "countryName": "US", "userAgentBrowser": browser}
        return {"dimensions": dims, "count": n, "sum": {"visits": v}, "avg": {"sampleInterval": interval}}

    out = summarize_rum(
        {
            "2026-10-02": [row("/", "", "Chrome", 2, 1), row("/heat", "www.bing.com", "ChromeHeadless", 15, 15)],
            "2026-10-03": [row("/", "", "Chrome", 10, 10, interval=10)],
        }
    )
    assert out["totals"] == {"pageloads": 12, "visits": 11}
    assert [r["pageloads"] for r in out["automated"]] == [15, 0]
    assert [r["refererHost"] for r in out["referers"]] == [""]
    assert out["sampled_days"] == {"2026-10-03": 10}


def test_a_day_sampled_out_to_no_rows_is_an_estimate_not_a_zero():
    out = summarize_rum({"2026-10-11": [], "2026-10-19": []}, {"2026-10-11": 10, "2026-10-19": 1})
    assert [r["pageloads"] for r in out["by_date"]] == [0, 0]
    assert out["sampled_days"] == {"2026-10-11": 10}


def test_a_repulled_day_replaces_the_ledger_including_families_gone_quiet():
    now = datetime(2026, 11, 29, 12, tzinfo=UTC)
    ledger = {"by_family": {"GPTBot": {"2026-11-28": 4}, "bingbot": {"2026-11-20": 2}}, "pulled": {}}
    cf = {"crawlers": {"bingbot": {"by_date": {"2026-11-28": 7}}}, "crawl_days_missing": {}}
    out = fetch_signals.merge_crawl(cf, ledger, now)
    assert out["by_family"]["GPTBot"] == {}  # re-pulled 11-28 had no GPTBot fetch
    assert out["by_family"]["bingbot"] == {"2026-11-20": 2, "2026-11-28": 7}  # 11-20 is outside the pull


class _Answer:
    def __init__(self, body):
        self.body = body

    def raise_for_status(self):
        pass

    def json(self):
        return self.body


def test_cloudflare_try_again_later_is_retried_and_other_errors_are_not(monkeypatch):
    busy = {"errors": [{"message": "unable to execute query, please try again later"}]}
    answers = [busy, {"data": {"ok": 1}}]
    monkeypatch.setattr(sources.requests, "post", lambda *a, **k: _Answer(answers.pop(0)))
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    assert sources._graphql("t", "q", {}) == {"ok": 1}

    answers[:] = [{"errors": [{"message": "zone not found"}]}, {"data": {"ok": 1}}]
    with pytest.raises(RuntimeError, match="zone not found"):
        sources._graphql("t", "q", {})

    answers[:] = [busy, busy, busy]
    with pytest.raises(RuntimeError, match="try again later"):
        sources._graphql("t", "q", {})


def test_audit_meta_counts_characters_not_entities():
    import seo_audit

    page = '<meta name="description" content="The UK&#x27;s footprint &amp; more"/>'
    assert seo_audit.meta(page, "description") == "The UK's footprint & more"


def test_once_indexed_reads_only_indexed_urls_from_ok_snapshots():
    from seo_audit import once_indexed

    def snap(status, urls):
        return {"sources": {"index_coverage": {"status": status, "data": {"urls": urls}}}}

    snaps = [
        snap("ok", [{"url": "https://x/a", "coverage": "Submitted and indexed"},
                    {"url": "https://x/b", "coverage": "URL is unknown to Google"}]),
        snap("ok", [{"url": "https://x/c", "coverage": "Submitted and indexed"}]),
        {"sources": {"index_coverage": {"status": "unconfigured", "reason": "no secret"}}},
    ]
    assert once_indexed(snaps) == {"https://x/a", "https://x/c"}
