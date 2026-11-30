# SEO worklog

Newest entry first. The routine appends here and commits. This file is how the next run inherits what the last one
learned, so write for a stranger, not for yourself. It is public: aggregates and page paths only.

One entry per run. Record what you **tried** and what **happened**, not what you intended. A dead end recorded here
is worth more than a win nobody wrote down: it stops the next run spending an afternoon on it.

**The lag rule.** Search Console reports two days behind, and a change takes days to weeks to move rankings. Every
change gets a `Review after` date. Until then, do not judge it, do not revert it, and do not ship a competing change
to the same page. The Open bets table is the list in flight.

Template:

```
## YYYY-MM-DD — <the one thing this run learned or did, as a sentence>

**Growth.** growth.py's headline: per-day arrivals, last 7 days against the 7 before, understanding (engaged
sessions, views opened, AI referrals), the leading indicators. Say which clock each number is on.

**Signals.** What each source said, with the delta against the compared snapshot. Name every source that was
unconfigured or failed: a missing source is not a zero.

**Audit.** What changed since the last run. Not a list of passes.

**Bets reviewed.** Each bet that came due: what it predicted, what happened, keep / revert / extend.

**Read.** What the data actually says. The query, page or crawler that stands out, and why.

**Changes.** What shipped, with commit hashes. One line each. For a new page type, the three questions answered.

**Considered and not done.** And why, so the next run does not reconsider it from scratch.

**Asks for the owner.** Anything on the ask-first list, with the evidence.

**Next.** What the next run should pick up first.
```

## Open bets

Changes shipped and awaiting their review date. Move a bet out when it is reviewed, into the entry that reviews it.

| Shipped | Change | Expected effect | Review after |
|---|---|---|---|
| 2026-11-29 | **Source pages titled "…: source and licence"**, and the build fails on any duplicate `<title>` among sitemap pages. | The 111 source pages stop competing with their data pages for the same title: `/sources/andre-2024` and `/data/attitudes/andre-2024/climate-support` are both indexed under distinct titles. | The first index_coverage snapshot, then 2026-12-20 |

---

## 2026-11-29 — The routine exists (tools, playbook, GA4 with consent); no source was readable yet, so this was a setup run

**Growth.** No snapshot yet. No source was configured on this machine, so there is no clock to read.

**Signals.** None pulled. Search Console, index coverage and GA4 need the `seo-reader` account on the property and
in GA4. Bing and Cloudflare need their secrets in the secrets project (README, "One-time setup").

**Audit.** The first run against production: 13 pass, 2 warnings, 4 fail.
- **Sitemap pages:** `/sources/andre-2024` had the same title as its one indicator's page. Fixed at the root (see
  Changes).
- **Structured data:** 11 data pages had no Dataset markup. Every one is a no-derivatives or display-only indicator,
  which by rule 6 has no download to describe, so the check was wrong. It now asks for Dataset only where the live
  catalogue says `downloadable`, and passes.
- **GA4 tag and CSP:** expected to fail, since this run adds them. Both pass once the measurement ID is set and the
  site redeploys.
- **Warnings:** 8 descriptions are over 165 characters (`/zero` 260, the Kulp–Strauss pages 167, the FAOSTAT share
  168). The deployed-build comparison read a stale local `web/out`.

**Changes.**
- `tools/seo/`: signals (Search Console, URL Inspection, GA4, Bing, the Cloudflare crawl and Web Analytics), the
  audit and the growth report, ported from gigabiome.
- `web/`: GA4 with Consent Mode denied by default. EEA, UK and Swiss time zones are asked, only the production host
  is counted, and `?envdash_analytics=off` opts an operator's browser out. The privacy page is rewritten, with a
  switch to change the choice.
- Source page titles, and the duplicate-title build check.

**Considered and not done.**
- Per-place pages for the drill-downs: the largest lever, since every `?v=` view canonicalises to its chapter. It
  needs demand data first, so it waits for Search Console and GA4.
- Shortening the 8 long descriptions also waits, to see which of those pages earn impressions.

**Asks for the owner.** From README "One-time setup":
- the GA4 property and its measurement ID;
- the reader account on Search Console (Full) and on GA4 (Viewer);
- the Cloudflare analytics token and the Bing key in the secrets project.

**Next.** The first run with data: read index coverage per page type before anything else.
