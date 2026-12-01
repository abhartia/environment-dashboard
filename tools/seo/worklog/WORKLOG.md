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
| 2026-11-30 | **Header links to `/data` and `/sources` on every page** (`9147af2`), server-rendered; check-build requires both. | Google discovers both hubs, then the 25 data pages it called "URL is unknown" (they hang only from the hubs and their source pages). Index state per type: hub 0/2 and dataset 180/215 today. | 2026-12-14 |
| 2026-11-29 | **Source pages titled "…: source and licence"**, and the build fails on any duplicate `<title>` among sitemap pages. | The 111 source pages stop competing with their data pages for the same title: `/sources/andre-2024` and `/data/attitudes/andre-2024/climate-support` are both indexed under distinct titles. | The first index_coverage snapshot, then 2026-12-20 |

---

## 2026-11-30 — First run with every source answering: the data hubs were invisible to crawlers, and now are not

**Growth.** One snapshot, so the per-day series are the sources' own 28-day histories. Google (Search Console's
clock, lagging about two days): 98 impressions in the last 7 days against 106 the 7 before (-8%), 0 clicks against
1; 967 impressions and 6 clicks in 28 days. Bing: 0 impressions in 28 days. Every visitor (Web Analytics): 525 visits
in the last 7 days against 534 (-2%), 2,499 in 28 days. Readers who allow analytics (GA4, live since 2026-11-29):
46 sessions, 15 engaged, 3 engaged from organic search; ChatGPT referred 18 sessions (10 engaged). Dashboard views
opened beyond a chapter's first screen: 5 of 79 page views (0.11 per session). Web Analytics referrers from AI
assistants: Gemini 11, ChatGPT 2, Perplexity 1.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. No compare
snapshot existed. The first fetch was stopped after 40 minutes, looking hung: URL Inspection takes about 6.2 seconds
per call on Google's side, and 343 sequential calls outlast the routine's tool timeouts. Fixed (`f27c7ab`), and the
fetch now takes 5.5 minutes.
- **Index coverage** (URL Inspection, every sitemap URL): chapter 9/9, home 1/1, source 107/110, dataset 180/215,
  reference 3/6, hub 0/2. Not indexed: 32 "URL is unknown to Google", 7 "Discovered - currently not indexed",
  4 "Crawled - currently not indexed". The sitemap was last downloaded 2026-11-27, before our newest `<lastmod>`
  (2026-11-29).
- **Search Console:** ranked and ignored, with no click at position 1–5: `/data/food/faostat/livestock-ch4-by-animal`
  (119 impressions, position 1.4; its queries are all withheld as rare), `/data/ev/iea/sales-share` (118; the queries
  are searches for the IEA's API URL, developers rather than our readers), `/sources/faostat` (84). UK footprint
  queries ("average carbon footprint uk") reach `/sources/defra-uk-carbon-footprint` at position 89.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 27,472, ChatGPT-User 570, Googlebot 423, bingbot 310,
  PerplexityBot 271, Applebot 114, GPTBot 43. Claude-User (11), Amazonbot, DuckDuckBot and meta-externalagent have
  no published IP list and are not counted as crawling.

**Audit.** 18 pass, 1 warning, 0 fail. No change from 2026-11-29: the same 8 descriptions over 165 characters.
`deployed build` passes after the push.

**Bets reviewed.** None due. The source-title bet (2026-11-29) now has its first index snapshot: 107 of 110 source
pages are indexed. Its review stays on 2026-12-20.

**Read.**
- **Discovery, not quality, is the gap.** 32 of the 41 unindexed URLs are "unknown", not "declined". `/data` had 0
  internal links in the build and `/sources` 1 (from `/methods`). The only link to them was in the menu sheet, which
  is fetched on first open, so it never appears in the HTML a crawler reads. The 25 unknown data pages each hang only
  from `/data` and their source page. Google found the other 180 through the sitemap and chapter links, slowly.
  The page most loaded by every visitor, `/data/co2/noaa-gml/annual-global` (247 loads in 28 days), is "Discovered -
  currently not indexed" and has the same two links.
- **OAI-SearchBot spends most of its fetches on RSC payloads.** Each chapter's `__next._tree.txt` and
  `__next.…__PAGE__.txt` are fetched about as often as its HTML (about 550–600 a week each). This is the simmerlist
  pattern (PATTERNS.md), now seen here.
- **`/favicon.ico` answered 404 795 times** in 7 days to OAI-SearchBot alone. The site has no favicon at all.

**Changes.**
- `f27c7ab` tools/seo: URL Inspection runs on 8 workers, each with its own session. The fetch went from 35+ minutes
  to 5.5.
- `9147af2` The header renders Data, Sources and About on every page. They are hidden visually between 1280 and 1439
  pixels, where the chapter nav fills the bar (measured 11 px of overflow at 1280); the markup is identical at every
  width. check-build fails any indexable page without both hub links, and `docs/dashboard.md` says why. Checked
  headless in Edge at 10 widths from 375 to 1920 (no overflow) and on production after the deploy. The preview pane
  was declined for this unattended run.

**Considered and not done.**
- **Disallowing the RSC payloads in robots** (`/*__next.`), as simmerlist did. It is a second change to every page on
  the day the header changed. Googlebot also fetches some of these files, and blocking a file a page's render needs
  can hurt its rendering. Next run: check that the static HTML renders without them, then decide.
- **A favicon.** The cheapest fix for 795 weekly 404s, but it is a brand asset: the `Mark` component's SVG as
  `app/icon.svg` is the obvious candidate. Next run, or the owner's call.
- **Retitling the ranked-and-ignored data pages.** Their queries are withheld (livestock) or are developers looking
  for an API (IEA EVs). Nothing says the title is the problem yet.
- **Per-place pages.** The UK footprint queries rank at 89 and the impressions are too few to choose 25 places. Wait.

**Asks for the owner.**
- Optional: in Search Console, resubmitting the sitemap or requesting indexing for `/data` and `/sources` would speed
  up discovery. Per PATTERNS.md it buys a crawl, not an index entry; the header links should do it within days on
  their own. Not done: no standing permission.
- Bing shows 0 impressions in 28 days while bingbot made 310 verified fetches in 7. Worth a look in Bing Webmaster
  Tools' index explorer for anything blocked.

**Next.** Recount hub and dataset coverage, and see whether Google read the sitemap after 2026-11-29. Then decide the
robots rule for RSC payloads (verify rendering first) and the favicon.

**Search Console, 2026-12-01 (owner session, Claude in Chrome; PLAYBOOK step 6b).**
- The Sitemaps page shows the sitemap last read on 2026-12-01: 343 pages, status Success. That is after our newest
  `<lastmod>`, so no resubmit.
- Indexing requested for `/data` and `/sources` (both "URL is unknown to Google", "No referring sitemaps detected",
  no referring page) and for `/data/co2/noaa-gml/annual-global` ("Discovered - currently not indexed", referred by
  the sitemap and `/sources/noaa-gml-trends`). Google answered "added to a priority crawl queue" for all three.
- Not before 2026-12-15: request any of these three again. They are judged with the header-links bet on 2026-12-14.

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
