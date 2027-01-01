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
| 2026-12-20 | **"On the dashboard" links on data pages** (`d4823f9`): each data page lists the shallowest view in each chapter (and the home page's future maps) whose node shows its indicator, by chapter name and breadcrumb. 209 of 220 data pages carry at least one. | Readers who land on a data page (1,018 of 1,746 GA4 page views in 28 days) go on into the story: `chapter-view` page views rise from 45 in 28 days (0.04 per session) and chapter page views from 108. Crawlers follow them: verified OAI-SearchBot and Googlebot fetches of chapters hold or rise. No title or description changed, so it does not compete with the 2026-12-23 description bet. | 2027-01-03 |
| 2026-12-23 | **Source page descriptions from the source's own description** (`79b6ccc`), replacing "<publisher>: <title>. Licence, citation, files…" cut at 158 characters, often mid-word. All 114 source pages; titles unchanged. | Bing clicks per impression on source pages rise: 26 clicks on 1,595 impressions (1.6%) in the page rows of the 2026-12-23 snapshot. Bing recrawls slowly, so read only weeks after 2026-12-30. | 2027-01-20 |
| 2026-12-23 | **Every page under the 2 MB Googlebot reads** (`1de5812`): six data pages were 2.0 to 7.2 MB; the largest is now 1.85 MB, and check-build enforces the limit. | The four of the six that were not indexed get indexed: `/data/forcing/igcc-2025/erf-by-agent` (unknown), `/data/lcoe/desnz-2025/new-plants-uk`, `/data/co2/bereiter-2015/800k`, `/data/ghg/climate-trace/by-subsector` (crawled, not indexed). If the last three are recrawled and still declined, size was not the reason. | 2027-01-06 |

---

## 2027-01-01 — The 2026-12-29 requests all held, two long-declined pages among them; no site change

**Growth.** Twenty-eight snapshots. growth.py's last 7 days against the 7 before, which include unfilled days: Google
impressions 164 against 360 (-54%), 1 click against 2; Bing 438 against 600 (-27%), 6 clicks against 10; visits from
everyone 541 against 603 (-10%). On 2026-12-24 to 2026-12-30 against the week before: Google (Search Console's clock,
2026-12-30 may still be filling) 241 impressions against 282 (-15%), 1 click against 3; Bing 532 against 764 (-30%), 8
clicks against 9; visits from everyone (Web Analytics, some days sampled) 707 against 490 (+44%). Readers who allow
analytics (GA4): 318 sessions against 317, 66 engaged against 69. AI assistant channel 34 sessions against 50 (17
engaged against 22); organic search 16 against 12 (4 engaged against 5). ChatGPT referred 301 sessions in 28 days (151
engaged). Views opened beyond a chapter's first screen: 84 of 1,862 page views in 28 days, 0.06 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. Compared with
2026-12-25.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 114/114, dataset 219/221 (crawled-not-indexed
  2), reference 3/6 (unknown: `/status`, `/privacy`, `/accessibility`).
- **Sitemap:** last read 2026-12-29 22:09 UTC, after our newest `<lastmod>`: no resubmission due.
- **Bing:** 772 pages in its index on 2026-12-31, 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 8,795 (-11% on the 7 before), ChatGPT-User 1,226 (+80%), bingbot
  474, PerplexityBot 442, Googlebot 402, GPTBot 36, Applebot 29.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` to compare (nothing was built), and the 6 retired addresses,
unchanged.

**Bets reviewed.**
- **Request indexing, 2026-12-29.** Predicted: the six new 2026-vintage pages indexed within one to three days. Happened:
  all six read indexed, crawled the same evening. `/data/farms/faostat-wcad/holdings` and `/sources/wb-cckp`, declined
  since 2026-12-12 and 2026-11-26 and never over 2 MB, and `/people` read indexed too. (The row said ten pages and
  named nine.) **Closed.** So a request can get a declined page indexed without any size change, and the 2 MB bet's
  three requested-and-shrunk pages do not show that size was the reason.

**Read.**
- **Two of the formerly oversized pages now draw Google impressions:** `/data/forcing/igcc-2025/erf-by-agent` 13 and
  `/data/lcoe/desnz-2025/new-plants-uk` 11 in the 28-day rows, from none on 2026-12-25.
- **Google's daily impressions are lower since 2026-12-27** (35, 19, 21, 25 against 40 to 58 from 2026-12-20 to
  2026-12-26). The later days may still fill, and no cause is shown. By page, the largest 28-day loss against
  2026-12-25 is `/sources/defra-uk-carbon-footprint` (50 to 27, position 55).
- **The only two pages Google declines are still the two daily Copernicus tables.**

**Changes.** None to the site.

**Search Console actions.** None, and Chrome was not opened: no page is new, changed or newly linked since the
2026-12-29 requests, and the sitemap has been read.

**Considered and not done.**
- **Request indexing for the two Copernicus pages:** it would blur the 2 MB bet.
- **Any title, description or link change:** data and source pages are under open bets until 2027-01-03 and later.

**Asks for the owner.** Unchanged: whether to rewrite git history to remove the click ids and session tokens in older
snapshots; redirects for the retired vintages (6 addresses answer 404); Bing Webmaster Tools' Search Performance by
page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration to start without a prompt.

**Next.** On 2027-01-03 review the "On the dashboard" links; on 2027-01-06 the 2 MB bet, with the two Copernicus daily
pages; check whether Google's daily impressions since 2026-12-27 filled in or stayed low.

## 2026-12-31 — A quiet day: the last complete weeks show Google flat to up and Bing down; no bet due, no change

**Growth.** Twenty-seven snapshots. growth.py's last-7-days figure for Google impressions (191 against 331, -42%)
counts days Search Console has not finished filling. On complete weeks, 2026-12-23 to 2026-12-29 against 2026-12-16 to
2026-12-22: Google (Search Console's clock) 266 impressions against 240 (+11%), 1 click against 3; Bing 536 against 837
(-36%), 8 clicks against 13, over Christmas. 754 Google impressions and 6 clicks in 28 days; Bing 3,152 and 38. Every
visitor (Web Analytics): 627 visits against 569 (+10%). Readers who allow analytics (GA4), 2026-12-24 to 2026-12-30
against the week before: 318 sessions against 317, 66 engaged against 69. ChatGPT referred 324 sessions in 28 days (160
engaged). Views opened beyond a chapter's first screen: 84 of 1,897 page views in 28 days, 0.06 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. Compared with
2026-12-24. There is no 2026-12-30 snapshot.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 114/114, dataset 219/221 (crawled-not-indexed
  2), reference 3/6 (unknown: `/status`, `/privacy`, `/accessibility`).
- **Sitemap:** last read 2026-12-29 22:09 UTC, after our newest `<lastmod>`: no resubmission due.
- **Bing:** 764 pages in its index on 2026-12-30, 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 8,967 (-10%), ChatGPT-User 1,155 (+74%), bingbot 540, PerplexityBot
  420, Googlebot 387, GPTBot 37, Applebot 35.

**Audit.** 18 pass, 1 warning, 0 fail. The warning is the 6 retired addresses, unchanged. The first build in the fresh
worktree failed until `envdash private pull` fetched the 12 private exports: the main checkout's `data-private/` is
older than the data.

**Bets reviewed.** None came due.

Early readings, not verdicts: all 10 pages requested on 2026-12-29 now read indexed (review after 2027-01-01).

**Read.**
- **The only two pages Google declines are the two daily Copernicus tables**, both under 2 MB since 2026-12-23. The
  2 MB bet (2027-01-06) covers them.
- **ChatGPT-User fetches keep rising** while the visits everyone makes hold about level.

**Changes.** None to the site.

**Search Console actions.** None, and Chrome was not opened: no page is new, changed or newly linked since the
2026-12-29 requests, and the sitemap has been read.

**Considered and not done.**
- **Request indexing for the three unknown reference pages:** they answer no climate question and are not new.
- **Request indexing for the two Copernicus pages:** it would blur the 2 MB bet.
- **Any title, description or link change:** data and source pages are under open bets until 2027-01-03 and later.

**Asks for the owner.** Unchanged: whether to rewrite git history to remove the click ids and session tokens in older
snapshots; redirects for the retired vintages (6 addresses answer 404); Bing Webmaster Tools' Search Performance by
page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration to start without a prompt.

**Next.** On 2027-01-01 review the 2026-12-29 requests; on 2027-01-03 the "On the dashboard" links; on 2027-01-06 the
2 MB bet, with the two Copernicus daily pages.

## 2026-12-29 — The unfinished 2026-12-27 run is shipped: public snapshots no longer keep click ids or session tokens; ten pages requested, the sitemap resubmitted

**Growth.** Twenty-six snapshots. Google (Search Console's clock, about two days behind): 258 impressions in the last 7
days against 240 (+8%), 1 click against 3; 755 impressions and 7 clicks in 28 days. The step up of 2026-12-19 has
become a level. Bing: 308 impressions against 837 and 3 clicks against 13, with its last days not yet filled. Every
visitor (Web Analytics): 694 visits against 595 (+17%). Readers who allow analytics (GA4): 287 sessions against 383
(-25%), 62 engaged against 89 (-30%), 4 engaged from organic search (10). ChatGPT referred 384 sessions in 28 days (190
engaged); verified ChatGPT-User fetches rose to 1,018 in 7 days against 527 (+93%). Views opened beyond a chapter's
first screen: 83 of 1,996 page views in 28 days, 0.05 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. Compared with
2026-12-22. There is no 2026-12-28 snapshot.
- **Index coverage** (before today's requests): chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 112/114, reference
  3/6, dataset 213/221 (unknown 5, crawled-not-indexed 3). The unknown ones are the 2026 vintages the 2026-12-27 data
  run added.
- **Sitemap:** last read 2026-12-25, before our newest `<lastmod>` (2026-12-27): resubmitted.
- **Bing:** 735 pages in its index on 2026-12-28, 1 crawl error.

**Audit.** 17 pass, 2 warnings, 0 fail. `dropped indexed URLs` grew from 1 to 6: the 2026-12-27 data run retired two
Lancet Countdown 2025 smoke pages, two Net Zero Tracker 2025 pages and their source page, all indexed, all 404 now.

**Bets reviewed.**
- **Request indexing, 2026-12-24 (4 pages).** Predicted: indexed within one to three days and staying. Happened: all 4
  read indexed today. **Closed.**

**Read.**
- **Both daily Copernicus pages are now out of Google's index.** `/data/sst/c3s-climate-pulse/daily-60s-60n-1991-2020`
  was recrawled on 2026-12-27, under 2 MB, and reads "Crawled - currently not indexed", as its temperature sibling has
  since 2026-12-24. These are the two longest tables on the site. Not judged while the 2 MB bet is open (2027-01-06).
- **A run that stops half way leaves no trace but its worktree.** The 2026-12-27 run fetched its snapshot and wrote a
  fix, then left both uncommitted; its worktree was found and used by this run.

**Changes.**
- `db819ca` Committed snapshots keep only the site's own query parameters (from the 2026-12-27 run). Earlier files held
  Facebook click ids and a few session tokens in GA4 paths. The 24 earlier snapshots are rewritten with session,
  engagement and view totals unchanged (checked file by file). tools/seo tests (19), typecheck, lint, 248 web tests
  and the build passed. No change to `web/`.

**Search Console actions (Claude in Chrome, "Browser 1", which had access).** Sitemap resubmitted ("submitted
successfully"). Request indexing accepted for the 10 pages in the Open bets table, no quota refusal. The six new pages
read "Discovered" with no referring page. Tab closed.

**Considered and not done.**
- **Redirecting the retired pages:** still on the ask-first list (2026-12-06).
- **Any title, description or link change:** data and source pages are under open bets until 2027-01-03 and later.

**Asks for the owner.**
- The public repo's **git history** still holds the click ids and session tokens that the current files no longer do.
  Removing them means rewriting history and force-pushing `main`; the routine will not do that without being asked.
- Redirect retired vintages to their successors (the 2026-12-06 proposal): now 6 indexed addresses answer 404.
- Unchanged: Bing Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static`
  launch configuration to start without a prompt.

**Next.** On 2027-01-01 review today's requests; on 2027-01-03 the "On the dashboard" links; on 2027-01-06 the 2 MB bet,
with the two Copernicus daily pages.

## 2026-12-26 — The 2026-12-23 requests all held, the four formerly oversized pages included; ChatGPT reads more pages for people while fewer click through; no site change

**Growth.** Twenty-four snapshots. Google (Search Console's clock, about two days behind): 312 impressions in the last
7 days against 129 (+142%), 1 click against 2; 718 impressions and 6 clicks in 28 days. 2026-12-19 to 2026-12-26 read
70, 47, 40, 58, 50, 54, 41 and 22 (the last two still filling): the step up of 2026-12-19 holds and is not climbing.
Bing: 513 impressions against 930 and 8 clicks against 10, but it has reported nothing after 2026-12-24. On the five
days it has, 2026-12-20 to 2026-12-24 read 513 against 768 for the same weekdays a week earlier (−33%), 8 clicks against
9. Every visitor (Web Analytics): 597 visits against 733 (−19%). Readers who allow analytics (GA4): 313 sessions
against 410 (−24%), 60 engaged against 128 (−53%), 4 engaged from organic search (14). ChatGPT referred 415 sessions in
28 days (205 engaged). Views opened beyond a chapter's first screen: 73 of 2,064 page views in 28 days, 0.05 per
session (72 of 2,021 yesterday).

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. Compared with
2026-12-18 (there is no 2026-12-19 snapshot).
- **Index coverage**, unchanged since yesterday: chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 113/114, reference
  3/6, dataset 218/220 (crawled-not-indexed 2, unknown 0).
- **Sitemap:** last read 2026-12-25 13:35 UTC, after our newest `<lastmod>`: no resubmission due.
- **Bing:** 709 pages in its index on 2026-12-25 (700 the day before), 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 10,327 (−14%), ChatGPT-User 794 (+46%), bingbot 690 (+10%),
  Googlebot 439 (+16%), PerplexityBot 437 (+37%), Applebot 112, GPTBot 75. YandexBot (516), DuckDuckBot (242), Amazonbot
  (232), meta-externalagent (197), Claude-User (69) unverifiable, so not counted.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` to compare (nothing was built), and the known
retired `/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Request indexing, 2026-12-23 (8 pages).** Predicted: the four pages never seen by Google indexed within one to
  three days; the four once over 2 MB are the test of the size bet. Happened: all 8 were indexed the next day and
  still are. **Closed.** The size bet itself stays open to 2027-01-06: those four were both made smaller and
  requested, so the result does not separate the two.

Early reading, not a verdict: the 2026-12-24 batch, all 4 indexed.

**Read.**
- **ChatGPT is reading the site for more people and sending fewer.** GA4's AI assistant channel: 36 sessions in the last 7
  days against 97 (15 engaged against 53), which is 38 of the 68 engaged sessions lost. Verified ChatGPT-User fetches rose
  over the same days, from 73 on 2026-12-20 to 180 on 2026-12-25 (128 on 2026-12-26). Most fetched in 7 days:
  `/sources/iea-gevo-2026` (40), `/` (38), `/data/sea-ice-extent/nsidc/arctic-september` (25), `/sources/un-wpp-2024`
  (25). The site is being used as a source; the click is what fell. Christmas week, small counts, no cause shown.
- **`/data/temp/c3s-climate-pulse/daily-1991-2020` is still out of the index**, on the same crawl of 2026-12-24. Its
  sibling `/data/sst/c3s-climate-pulse/daily-60s-60n-1991-2020` is still indexed, on its crawl of 2026-11-01.
- **Demand for a place is still too thin for place pages.** A pattern match on country names in Bing's query rows
  finds 159 impressions and 3 clicks, and what it finds is mostly the UK government's conversion factors, Natural Earth's
  country shapes and EDGAR's "all world countries" table by name. Only a handful ask about a place's own climate
  numbers ("ember japan carbon intensity 2025", "south africas ghg per person 2026"). That does not choose 25 subjects.

**Changes.** None to the site.

**Search Console actions.** None: no Chrome browser was connected (the list was empty on two checks in this run), the
second day running.

**Considered and not done.**
- **Request indexing for `/data/farms/faostat-wcad/holdings` and `/sources/wb-cckp`:** still the first two to send, for
  the reasons in the 2026-12-25 entry. ChatGPT-User fetched `/sources/wb-cckp` 11 times this week, so it is a page
  people's questions reach. Not sent, for want of Chrome.
- **Place pages:** see Read.
- **Any title, description or link change:** data and source pages are under open bets until 2027-01-03 and later.
- **A web build and its tests:** no site file changed. The tools/seo tests pass (17).

**Asks for the owner.** Again: have Chrome open with the Claude extension connected when this routine runs (two runs
missed). Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal); Bing Webmaster Tools'
Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration to start without
a prompt.

**Next.** If Chrome is connected, request the two pages above. On 2026-12-27 review the 2026-12-24 batch. On 2027-01-03
the "On the dashboard" links; on 2027-01-06 the 2 MB bet.

## 2026-12-25 — Every data page Google had never seen is now indexed; the fall in engaged readers is mostly fewer arrivals from ChatGPT; Chrome was not connected, so no requests

**Growth.** Twenty-three snapshots. Google (Search Console's clock, about two days behind): 341 impressions in the last
7 days against 70 (+387%), 2 clicks against 1; 693 impressions and 6 clicks in 28 days. The last seven days read 70,
47, 40, 58, 50, 54 and 22 (the last two still filling): the step up of 2026-12-19 has held, and it is still a level, not
a climb. Bing: 506 impressions against 938 and 8 clicks against 9, but it has reported nothing after 2026-12-23. On the
five days it has, 2026-12-19 to 2026-12-23 read 506 against 680 for the same weekdays a week earlier (−26%), 8 clicks
against 8. Every visitor (Web Analytics): 624 visits against 689 (−9%). Readers who allow analytics (GA4): 318
sessions against 394 (−19%), 60 engaged against 129 (−53%), 4 engaged from organic search (14). ChatGPT referred 414
sessions in 28 days (205 engaged). Views opened beyond a chapter's first screen: 72 of 2,021 page views in 28 days, 0.05
per session (66 of 1,962 yesterday).

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 113/114, reference 3/6, dataset 218/220
  (crawled-not-indexed 2, unknown 0). Dataset is +4 from yesterday's four requests.
- **Sitemap:** Google read it again on 2026-12-25 13:35 UTC, after our newest `<lastmod>`: no resubmission due.
- **Bing:** 700 pages in its index on 2026-12-24 (689 the day before), 4 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 9,826 (−21%), ChatGPT-User 684 (+29%), bingbot 591 (−6%),
  PerplexityBot 432 (+41%), Googlebot 391 (−5%), Applebot 94, GPTBot 89. YandexBot (261, of which 249 today), Amazonbot
  (229), DuckDuckBot (186), meta-externalagent (176), Claude-User (52) unverifiable, so not counted.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` to compare (nothing was built), and the known
retired `/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Request indexing, 2026-12-22 (8 pages).** Predicted: indexed within one to three days. Happened: all 8 were indexed
  the next day and still are. **Closed.**

Early readings, not verdicts: the 2026-12-23 batch, all 8 still indexed, the four once over 2 MB included; the
2026-12-24 batch, all 4 indexed.

**Read.**
- **The fall in engaged readers is mostly ChatGPT's.** By GA4 channel, last 7 days against the 7 before: AI assistants 39
  sessions against 100 (19 engaged against 53), direct 262 against 263 (36 engaged against 57), organic search 11
  against 21 (4 against 14). AI assistants are 34 of the 69 engaged sessions lost. ChatGPT-User, which fetches a page
  for someone asking, rose 29% over the same days, so ChatGPT still reads the site while fewer people click through.
  These are small counts in Christmas week, and no cause is shown.
- **`/data/temp/c3s-climate-pulse/daily-1991-2020` is still out of the index**, on the same crawl of 2026-12-24 20:32 UTC.
  Its sibling `/data/sst/c3s-climate-pulse/daily-60s-60n-1991-2020` is still indexed.
- **Google's impressions still collect on pages nobody clicks:** `/sources/iucn-red-list-gbif` 82 at position 3.4,
  `/sources/faostat` 39, `/data/temp/hadcrut5/annual-1850-1900` 36, `/sources/unep-egr-2025` 30. The source pages are
  under the description bet.

**Changes.** None to the site.

**Search Console actions.** None: no Chrome browser was connected (the list was empty on two checks in this run).

**Considered and not done.**
- **Request indexing for `/data/farms/faostat-wcad/holdings` and `/sources/wb-cckp`** (crawled, not indexed, last
  crawled 2026-12-12 and 2026-11-26). Earlier runs declined because Google had read them. Both have changed since: the
  first gained its "On the dashboard" links and a lighter table, the second a new description. They would also be a
  control for the 2 MB bet: neither was ever over 2 MB (0.63 and 0.75 MB), so if a request gets them indexed, the
  request may explain the four oversized pages as well as size does. Not sent, for want of Chrome.
- **Any title, description or link change:** data and source pages are under open bets until 2027-01-03 and later.
- **A full web build and tests:** no site or tool file changed.

**Asks for the owner.** New: have Chrome open with the Claude extension connected when this routine runs. Unchanged:
redirect retired vintages to their successors (the 2026-12-06 proposal); Bing Webmaster Tools' Search Performance by page
for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration to start without a prompt.

**Next.** If Chrome is connected, request the two pages above. Review the 2026-12-23 batch on 2026-12-26 and the
2026-12-24 batch on 2026-12-27. Watch whether ChatGPT's referrals recover after the holidays. On 2027-01-03 the "On the
dashboard" links; on 2027-01-06 the 2 MB bet.

## 2026-12-24 — All eight pages requested yesterday are indexed, the four formerly oversized ones included; a fifth oversized page was recrawled and dropped; no site change

**Growth.** Twenty-two snapshots. Google (Search Console's clock, about two days behind): 307 impressions in the last 7
days against 74 (+315%), 2 clicks against 1; 662 impressions and 6 clicks in 28 days. The last six days read 70, 47,
40, 58, 50 and 30 (the last two still filling), against 5 to 28 a day in the nine before: the level has held, but it
stepped up once and is not climbing. Bing: 513 impressions against 975 and 8 clicks against 16, but it has reported nothing after
2026-12-22. On the five days it has, 2026-12-18 to 2026-12-22 read 513 against 651 for the same weekdays a week earlier
(−21%), 8 clicks against 11. Every visitor (Web Analytics): 561 visits against 739 (−24%). Readers who allow analytics
(GA4): 315 sessions against 396 (−20%), 63 engaged against 123 (−49%), 4 engaged from organic search (15). Readers are
down for a fourth run on both visitor sources; it is Christmas week, but no cause is shown by the data. ChatGPT
referred 409 sessions in 28 days (203 engaged). Views opened beyond a chapter's first screen: 66 of 1,962 page views in
28 days, 0.04 per session (58 of 1,909 yesterday).

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage** (before today's requests): chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 113/114, reference
  3/6, dataset 214/220 (unknown 4, crawled-not-indexed 2). Dataset is +8 from yesterday's eight requests and −1 for
  the page under Read.
- **Sitemap:** last read 2026-12-20 22:19 UTC, not before our newest `<lastmod>` (2026-12-20): no resubmission due.
- **Bing:** 689 pages in its index on 2026-12-23 (670 the day before), 3 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 10,002 (−17%), ChatGPT-User 677 (+37%), bingbot 540 (−15%),
  PerplexityBot 443 (+57%), Googlebot 428 (+6%), GPTBot 99, Applebot 71. Amazonbot (221), meta-externalagent (191),
  DuckDuckBot (188), Claude-User (44), ClaudeBot (16), YandexBot (12) unverifiable, so not counted.

**Audit.** 17 pass, 2 warnings, 0 fail. The warnings: no local `web/out` to compare (nothing was built), and the known
retired `/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.** None due. Early readings, not verdicts:
- **2026-12-22 requests:** all 8 still indexed.
- **2026-12-23 requests:** all 8 indexed, crawled between 22:11 and 23:32 UTC the same night.
- **The 2 MB bet:** its four pages are among those eight. That fits size being the reason, but does not prove it:
  they were also requested, and nearly every page requested here gets indexed.

**Read.**
- **`/data/temp/c3s-climate-pulse/daily-1991-2020` left the index today.** It was one of the two oversized pages that
  were indexed, on a crawl from 2026-10-25. Googlebot smartphone recrawled it on 2026-12-24 at 20:32 UTC, with the
  page already at 1.85 MB (the largest on the site), and it now reads "Crawled - currently not indexed". The fetch
  was successful, indexing is allowed, the sitemap and two referring pages are known. So being under 2 MB was not
  enough for this page. The cause is not known. Its sibling
  `/data/sst/c3s-climate-pulse/daily-60s-60n-1991-2020` is still indexed on a crawl from 2026-11-01, so its next
  recrawl is the comparison to watch.
- **Google's new impressions are concentrated.** Against the 2026-12-16 snapshot, `/sources/iucn-red-list-gbif` went
  from 0 to 64 (position 3.4), `/sources/unep-egr-2025` 0 to 28, `/sources/faostat` 11 to 38,
  `/data/ghg/faostat/by-sector` 0 to 25. None has a click. The three source pages are under the 2026-12-23 description bet.

**Changes.** None to the site.

**Search Console actions (Claude in Chrome, Browser 1, the only one connected, which had access).** Request indexing
accepted ("added to a priority crawl queue") for the last four data pages Google had never seen, listed in the Open
bets table. No quota refusal, on the third day running with accepted requests. Tab closed.

**Considered and not done.**
- **Request indexing for `daily-1991-2020`:** Google had read its current version two hours earlier, so there was
  nothing new for it to see, and a request would hide whether it returns by itself.
- **Making that page smaller again:** the 2 MB bet is open until 2027-01-06, and one page is no evidence for a new limit.
- **`/status`, `/accessibility`, `/privacy`** (not indexed): they answer no climate question. No request.
- **A full web build and tests:** no site or tool file changed.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal); Bing
Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration
to start without a prompt.

**Next.** On 2026-12-25 and 2026-12-26 review the two earlier request batches, on 2026-12-27 today's. Check whether
`daily-1991-2020` came back and whether the sea surface sibling was recrawled. On 2027-01-03 the "On the dashboard"
links; on 2027-01-06 the 2 MB bet.

## 2026-12-23 — Six data pages were larger than the 2 MB Googlebot reads, and four of them were not indexed; every page is now under it

**Growth.** Twenty-one snapshots. Google (Search Console's clock, about two days behind): 251 impressions in the last 7
days against 97 (+159%), 3 clicks against 1; 616 impressions and 6 clicks in 28 days. 2026-12-19 to 2026-12-22 read 70,
47, 40 and 58, against 5 to 28 in the nine days before, so the rise has held four days. Bing: 400 impressions against
1,006 and 4 clicks against 16, but it has reported nothing after 2026-12-20, so only four of the seven days count:
2026-12-17 to 2026-12-20 read 400 against 487 for the same weekdays a week earlier (−18%). Every visitor (Web
Analytics): 564 visits against 724 (−22%). Readers who allow analytics (GA4): 294 sessions against 436 (−33%), 67
engaged against 129 (−48%), 5 engaged from organic search (16). Readers are down for a third run on both visitor
sources, in the week before Christmas; no cause is claimed. ChatGPT referred 404 sessions in 28 days (200 engaged).
Views opened beyond a chapter's first screen: 58 of 1,909 page views in 28 days, 0.04 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage** (before today's requests): chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 113/114, reference
  3/6, dataset 207/220 (unknown 9, crawled-not-indexed 4). Dataset +6 and source +2 since yesterday are exactly
  yesterday's eight requests.
- **Sitemap:** last read 2026-12-20 22:19 UTC, not before our newest `<lastmod>` (2026-12-20): no resubmission due.
- **Bing:** 670 pages in its index on 2026-12-22 (651 the day before), 2 crawl errors. Its page rows are source pages
  above all: 1,595 of 1,795 impressions and 26 of 32 clicks; data pages 77 and 2.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 10,936 (+1%), bingbot 577 (+2%), ChatGPT-User 574 (+9%),
  PerplexityBot 398 (+42%), Googlebot 395 (−5%), GPTBot 101, Applebot 88. Amazonbot (191), meta-externalagent (179),
  DuckDuckBot (151), ClaudeBot (102), Claude-User (38), YandexBot (9) unverifiable, so not counted.

**Audit.** 18 pass, 1 warning, 0 fail after the last deploy. The warning is the known retired
`/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Data page descriptions (2026-12-02, `f75a3aa`).** Predicted: clicks start on ten data pages ranked 1 to 5 with 20 to
  82 impressions and none. Happened: they did not. Those ten fell from 411 impressions to 43 in 28 days
  (`/data/ev/iea/sales-share` 82 to 16, `/data/land-use/faostat/share-of-land-area` 81 to 1), still with no click; all
  data pages went from 791 impressions and 5 clicks to 286 and 2. On 2026-12-02 those pages' visible queries were
  mostly API hosts and file names, so there may have been few readers to win. The description is not blamed for the
  fall and gets no credit. **Keep** (it says what the data is), **closed without an effect.** The
  snippets Google shows were not looked at.
- **Request indexing, 2026-12-20 (9 pages).** All nine still "Submitted and indexed". **Closed.**

**Read.**
- **Page size is a cause nobody had looked at.** Request indexing failed yesterday and again today on
  `/data/forcing/igcc-2025/erf-by-agent` ("Oops! Something went wrong"), while the next page was accepted a minute
  later. That page was 7.2 MB of HTML. [Google's documentation](https://developers.google.com/search/docs/crawling-indexing/googlebot)
  says Googlebot reads the first 2 MB of a page and ignores the rest. Six pages were over it; four are not indexed, and
  the two that are were last crawled on 2026-10-25 and 2026-11-01. Below 2 MB, 334 of 347 are indexed. Six pages is a
  small sample, so it is a bet, not a finding. After the fix, the same page was accepted.
- **The weight was class names.** One collapsed table repeated about 120 bytes of styling per cell, in the markup and
  again in the payload. On the largest page the sources and licence began 4.3 MB in.
- **The UK footprint cluster is a ranking problem, not a title problem.** "average carbon footprint uk" sits at
  position 97, and `/data/footprint/defra/per-capita` is already titled "UK carbon footprint per resident, average".

**Changes.**
- `79b6ccc` Source page descriptions are the source's own registry description, cut at a word boundary by the helper
  the data pages use. 78 of 114 were cut before, often mid-word ("Licence, citati"). All 114 distinct.
- `1de5812` The figure table's styles sit once on its body, and a data page's table holds at most 3,000 rows (was
  5,000). Only `erf-by-agent` newly shows part of its rows (the latest 3,000 of 4,968, stated above the table; all are in
  the CSV and JSON); the two daily series already did. Largest page 7.2 MB to 1.85 MB. check-build fails on any HTML
  page over 2 MB. No link on the site points at a row that was dropped.
- Typecheck, lint, 247 tests and the build passed for both; Deploy and CI succeeded for both. The table was read on
  production after the deploy, analytics off, at desktop and 375 pixels: no sideways scroll, no console errors. It was
  not read before the deploy, because the `web-static` preview needed a person's approval. No `<lastmod>` moved.

**Search Console actions (Claude in Chrome, Browser 1, the only one connected, which had access).** Eight requests
accepted ("added to a priority crawl queue"), listed in the Open bets table: four before the second deploy, and the
four formerly oversized pages after it. `erf-by-agent` took three presses: an error before the fix, one press after it
that closed with no message and left the page "not requested", then accepted. Stopped there. Tab closed.

**Considered and not done.**
- **Retitling `/data/footprint/defra/per-capita`:** see above; its title already matches the query, and titles come from
  the pipeline. Dropped, not deferred.
- **`/sources/wb-cckp` and `/data/farms/faostat-wcad/holdings`** (crawled, not indexed, 0.75 and 0.64 MB): size does
  not explain them. No request.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal); Bing
Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration
to start without a prompt.

**Next.** On 2026-12-25 and 2026-12-26 review the two request batches. Still never seen by Google and not requested:
`/data/emissions/gcp-2025/fossil-co2-cumulative-share`, `/data/ghg/climate-trace/five-activities-total`,
`/data/future/wb-cckp/warming-countries`, `/data/action/ivanova-2020/options`. On 2027-01-03 the "On the dashboard" links;
on 2027-01-06 the 2 MB bet.

## 2026-12-22 — Google's request quota was back two days after a full batch: eight more pages requested; no site change

**Growth.** Twenty snapshots. Google (Search Console's clock, about two days behind): 218 impressions in the last 7
days against 114 (+91%), 3 clicks against 1; 589 impressions and 6 clicks in 28 days. The rise that was two days long
yesterday is now four (2026-12-19 to 2026-12-22 read 70, 47, 40 and 36, the last two still filling, against 5 to 28 in
the ten days before). Bing: 574 impressions against 1,036 (−45%), 8 clicks against 12, but its last two days are blank.
On the five days it has reported, 2026-12-16 to 2026-12-20 read 574 against 691 for the same weekdays a week earlier
(−17%), so it is softer, not halved. Every visitor (Web Analytics): 598 visits against 879 (−32%), on a source that
revises and gaps days. Readers who allow analytics (GA4): 361 sessions against 461 (−22%), 87 engaged against 122
(−29%), 10 engaged from organic search (13). Readers are down for a second day of reporting on both visitor sources; no
cause is claimed. ChatGPT referred 398 sessions in 28 days (198 engaged). Views opened beyond a chapter's first screen:
56 of 1,873 page views in 28 days, 0.04 per session (54 of 1,808 yesterday).

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage** (before today's requests): chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 111/114, reference
  3/6, dataset 201/220 (unknown 13, crawled-not-indexed 4, Discovered 2). The one change since yesterday: `/privacy`
  went from Discovered to unknown.
- **Sitemap:** last read by Google 2026-12-20 22:19 UTC; our newest `<lastmod>` is 2026-12-20: no resubmission due.
- **Search Console:** ranked and ignored: `/sources/iucn-red-list-gbif` (39 at 3.3),
  `/data/temp/hadcrut5/annual-1850-1900` (31 at 5.6), `/sources/faostat` (30 at 8.0), `/sources/natural-earth` (25 at
  25.8), `/data/ghg/faostat/by-sector` (22 at 5.8).
- **Bing:** 651 pages in its index on 2026-12-21 (640 the day before), 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,209 (+2%), bingbot 568 (+6%), ChatGPT-User 529 (−3%), Googlebot
  391 (−4%), PerplexityBot 388 (+32%), GPTBot 102, Applebot 82. Amazonbot (177), meta-externalagent (165), ClaudeBot
  (127), DuckDuckBot (122), Claude-User (26), YandexBot (9) unverifiable, so not counted.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` to compare, and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.** None due. Early reading: all 9 pages requested on 2026-12-20 still read indexed.

**Read.**
- **Google's rise sits partly on pages it only just indexed.** `/sources/iucn-red-list-gbif` (39 impressions),
  `/data/ghg/faostat/by-sector` (22) and `/data/species/iucn-red-list/threatened-count` (14, with a click) were
  indexed after their 2026-12-14 and 2026-12-15 requests and had no impressions in the 2026-12-15 snapshot. Pages indexed earlier rose
  too (`/data/temp/hadcrut5/annual-1850-1900` 7 to 31, `/sources/faostat` 11 to 30, `/sources/unep-egr-2025` 0 to 16),
  so new pages are not the whole of it.
- **The UK footprint source page earned its first click in this window**, while its 28-day impressions fell from 101
  to 59 against 2026-12-15.

**Changes.** None to the site.

**Search Console actions (Claude in Chrome, Browser 1, the only one connected, which had access).** Request indexing
was accepted ("added to a priority crawl queue") for the 8 pages in the Open bets table. The four with lastmod
2026-12-13 read "Discovered" with no referring page; the four Lancet 2025 pages read "unknown".
`/data/smoke/lancet-2025/wildfire-deaths` was **requested twice by mistake**: the next address was typed before the
confirmation had closed, so it never reached the box and the button pressed was still that page's. Wait two seconds
after Dismiss, and read the address under the box before pressing Request indexing. The tenth press,
`/data/forcing/igcc-2025/erf-by-agent`, failed with "Oops! Something went wrong", not "Quota Exceeded"; not retried, so
it is **not requested**. Tab closed.

**Considered and not done.**
- **Any title or description change:** the ranked-and-ignored data pages are what tomorrow's description review reads.
- **A full web build:** no site file changed.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal); Bing
Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration
to start without a prompt.

**Next.** On 2026-12-23 review the description bet and the 2026-12-20 requests, then decide on
`/data/footprint/defra/per-capita` for the UK cluster. When the quota allows, request
`/data/forcing/igcc-2025/erf-by-agent` first, then `/data/net-zero/nzt-2025/target-by-country`,
`/data/net-zero/nzt-2025/countries-by-status`, `/data/air-pollution/lancet-2025/deaths-by-sector-fuel`,
`/data/sea-level-contribution/imbie-2026/greenland`. On 2026-12-25 review today's requests; on 2027-01-03 the "On the
dashboard" links.

## 2026-12-21 — All nine pages requested yesterday were indexed within hours, and Google's quota allowed none today; no site change

**Growth.** Nineteen snapshots. Google (Search Console's clock, about two days behind): 166 impressions in the last 7
days against 111 (+50%), 2 clicks against 1; 541 impressions and 5 clicks in 28 days. Two days carry the rise
(2026-12-19 with 70 and 2026-12-20 with 47; the ten days before read 5 to 28), so it is a spike until it repeats.
Bing: 656 impressions against 1,108 (−41%), 8 clicks against 11, with its last two days blank (lag); 28 days read 2,985
impressions and 35 clicks. Every visitor (Web Analytics): 645 visits against 897 (−28%), on a source that revises
and gaps days. Readers who allow analytics (GA4): 378 sessions against 465 (−19%), 107 engaged against 116 (−8%), 9
engaged from organic search (11). All three reader and Bing series are down on the week; no cause is claimed. ChatGPT
referred 389 sessions in 28 days (193 engaged). Views opened beyond a chapter's first screen: 54 of 1,808 page views
in 28 days, 0.04 per session (45 of 1,746 yesterday).

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 111/114, reference 3/6, dataset 201/220
  (unknown 13, crawled-not-indexed 4, Discovered 2). Dataset +7 and source +2 since yesterday are exactly the nine
  requests.
- **Sitemap:** last read by Google 2026-12-20 22:19 UTC, not before our newest `<lastmod>` (2026-12-20): no
  resubmission due.
- **Search Console:** ranked and ignored: `/sources/iucn-red-list-gbif` (30 at 3.1), `/sources/faostat` (26 at 8.8),
  `/sources/natural-earth` (24 at 26.8), `/data/ghg/faostat/by-sector` (20 at 2.2),
  `/data/temp/hadcrut5/annual-1850-1900` (20 at 8.1).
- **Bing:** 640 pages in its index on 2026-12-20 (622 the day before), 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,381 (+1%), bingbot 570 (+18%), ChatGPT-User 536 (−8%), Googlebot
  419 (0%), PerplexityBot 379 (+28%), GPTBot 115 (+42%), Applebot 77. ClaudeBot (127), Amazonbot (170),
  meta-externalagent (135), DuckDuckBot (104), Claude-User (22), YandexBot (9) unverifiable, so not counted.

**Audit.** 17 pass, 2 warnings, 0 fail. The warnings: no local `web/out` to compare, and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404), both known.

**Bets reviewed.** None due. Early reading of the 2026-12-20 requests: all 9 "Submitted and indexed", crawled between
23:14 UTC and 00:13 UTC the same night. The formal review stays on 2026-12-23.

**Read.**
- **The UK footprint page is starting to show for the UK's emissions, not only its footprint.**
  `/sources/defra-uk-carbon-footprint` now appears for "uk ghg emissions" (7 at 21.6), "greenhouse gas emissions uk"
  (5 at 19.8), "uk carbon emissions" (2 at 25.5) and "uk carbon emissions by sector" (1 at 11), far better than the
  88 to 97 it holds for "average carbon footprint uk". Single-digit impressions, so nothing to act on yet. Read it
  again after the description review.
- **Yesterday's "On the dashboard" links read well.** Checked on the production `/data/ev/iea/sales-share` at desktop
  and at 375 pixels wide, with analytics off: the breadcrumb sits under the latest value, above the chart, with no
  sideways scroll. That closes yesterday's unverified point.

**Changes.** None to the site. In `tools/seo/sources.py`, URL Inspection runs 24 workers instead of 8. The day's fetch
took 6 min 3 s, most of it 353 inspections at about 6 s each; the inspection step alone now takes 1 min 36 s, about 220
calls a minute against the 600 allowed, with all 353 answered. The timing check spent a second set of 353
inspections from the 2,000-a-day quota.

**Search Console actions (Claude in Chrome, Browser 1, the only one connected, which had access).** One request
tried, `/data/disasters/noaa-billions/us-cost` (Discovered, no referring page): "Quota Exceeded". Stopped there. No
page was requested today. Tab closed. The address `/search-console/inspect?…&id=<url>` answers 404: open the property's
overview and type the URL in the inspection box.

**Considered and not done.**
- **Any title or description change:** the ranked-and-ignored pages are what the 2026-12-23 description review reads.
- **A full web build:** no site file changed, and the copied `data-private/` still lacks `events/studies.json`, so
  the build stops at sync-data. A run that changes the site needs `envdash private pull` first, as on 2026-12-20.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal); Bing
Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03; allow the `web-static` launch configuration
to start without a prompt.

**Next.** Request `/data/disasters/noaa-billions/us-cost` first, then `/data/extremes/igcc-2025/marine-heatwave-days`,
`/sources/world-weather-attribution`, `/sources/iturbide-2020-ar6-regions`,
`/data/air-pollution/lancet-2025/fossil-deaths`, `/data/smoke/lancet-2025/wildfire-deaths`,
`/data/drought/lancet-2025/land-share`, `/data/rain/lancet-2025/extreme-events`. On 2026-12-23 review the description bet
and the 2026-12-20 requests. On 2027-01-03 review the "On the dashboard" links.

## 2026-12-20 — Data pages now link into the dashboard; the index of views costs 15 seconds of build, not the minutes feared

**Growth.** Eighteen snapshots. Google (Search Console's clock, about two days behind): 144 impressions in the last 7
days against 128 (+12%), 2 clicks against 1; 525 impressions and 5 clicks in 28 days. The third soft week has turned,
on small numbers. Bing: 777 impressions against 1,119 (−31%), 8 clicks against 11; its last two days are blank (lag),
and its 28 days read 2,931 impressions and 34 clicks (1,993 and 25 a week ago). Every visitor (Web Analytics): 682
visits against 891 (−23%), on a source that revises and gaps days, so no fall is claimed. Readers who allow analytics
(GA4): 393 sessions against 454 (−13%), 113 engaged against 116 (−3%), 11 engaged from organic search (8). ChatGPT
referred 383 sessions in 28 days (190 engaged). Dashboard views opened beyond a chapter's first screen: 45 of 1,746
page views in 28 days, 0.04 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 109/114, reference 3/6, dataset 194/220
  (unknown 19, crawled-not-indexed 4, Discovered 3). All 14 pages requested 2026-12-14 to 2026-12-16 still indexed.
  `/data/farms/faostat-wcad/holdings` still crawled-not-indexed.
- **Sitemap:** today's weekly run replaced the Lancet 2025 work-hours pages with `/data/heat/lancet-2026/labour-hours-global`
  and `/data/heat/lancet-2026/labour-hours-per-worker` (lastmod 2026-12-20, both unknown to Google). Google had last read
  the sitemap 2026-12-19 01:18 UTC, so it was resubmitted; Search Console then showed it read on 2026-12-20.
- **Search Console:** the UK footprint cluster ("average carbon footprint uk" 23 impressions at 96.9) on
  `/sources/defra-uk-carbon-footprint`. Ranked and ignored, now near the top: `/sources/iucn-red-list-gbif` (26 at 3.1,
  indexed since its 2026-12-14 request), `/data/ghg/faostat/by-sector` (20 at 2.2, indexed since 2026-12-15),
  `/sources/faostat` (25 at 9.1), `/sources/natural-earth` (23 at 27.6). The two requested pages already rank in the
  top three within a week of being indexed.
- **Bing:** 622 pages in its index on 2026-12-19 (604 on 2026-12-17), 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,293 (−2%), bingbot 575 (+27%), ChatGPT-User 541 (−10%),
  Googlebot 441 (+8%), PerplexityBot 302, Applebot 78, GPTBot 37. ClaudeBot (127), Amazonbot (173), meta-externalagent
  (89), DuckDuckBot (85), Claude-User (21), YandexBot (8) unverifiable, so not counted as crawling.
- **Readers:** GA4 page views by type in 28 days: dataset 1,018, source 366, chapter 108, home 104, hub 57,
  chapter-view 45. Top landings `/data/co2/noaa-gml/annual-global` 52, `/data/ev/iea/sales-share` 36,
  `/data/food-loss/faostat/sdg-12-3-1a` 31, `/sources/un-wpp-2024` 31.

**Audit.** 18 pass, 1 warning, 0 fail after the deploy (the `deployed build` check passes against this worktree's
build). The one warning is unchanged: the retired `/data/heat/lancet-2025/heatwave-days-global` (404). The local
build needed `envdash private pull` with the R2 keys from the Keychain: the main checkout's `data-private/` lacked
`events/studies.json`.

**Bets reviewed.**
- **Source pages titled "…: source and licence" (2026-11-29).** Predicted: `/sources/andre-2024` and
  `/data/attitudes/andre-2024/climate-support` both indexed under distinct titles; source pages stop competing with
  their data pages. Happened: both "Submitted and indexed", each its own Google canonical; source pages 107/110 →
  109/114 indexed; the build has failed no duplicate title since. **Keep, closed.**

**Read.**
- **The data pages were the dead end, and the cost that stopped the fix was imaginary.** 2026-12-18's vitest
  prototype of an indicator-to-view index did not finish in 500 seconds, but the real build resolves all 2,139 nodes
  (emissions 811, people 569, future 247, food 175, heat 112, energy 107, zero 64, action 31, oceans 15, air 8) in a
  23-second build. With the index built once per build process, the build takes 38 seconds. The slowness was the
  test harness, not the trees.
- **Request indexing keeps working, and the pages it bought now rank.** `/sources/iucn-red-list-gbif` sits at position
  3.1 and `/data/ghg/faostat/by-sector` at 2.2, each within a week of its request. They show 0 clicks so far, which is
  the 2026-12-23 description bet's question.

**Changes.**
- `d4823f9` Data pages list "On the dashboard": the shallowest view per chapter that shows the indicator, labelled by
  chapter and breadcrumb (for example `/data/ev/iea/sales-share` → Energy › Electricity › Electric cars,
  `/energy?v=ev`; the future projections → The future › World, `/?mode=future`). 209 of 220 data pages; the other 11
  (EDGAR 2026, Poore and Nemecek, Carbon Brief attribution, the IPCC sea level and cost values, the CAT thermometer)
  are shown on no view, so they get none. Navigation only: no prose, no number. Deploy and CI succeeded; the live
  `/data/ev/iea/sales-share` carries the section. Not checked visually at desktop and phone widths: the `web-static`
  preview server needed a person's approval, and the built file read from disk renders without its styles. The
  markup reuses the page's own section, eyebrow and link classes.

**Search Console actions (Claude in Chrome, Browser 1, the only one connected, which had access).**
- Sitemap resubmitted (`https://environmentdashboard.org/sitemap.xml`): "submitted successfully"; last read then
  showed 2026-12-20.
- URL Inspection and Request indexing, each "added to a priority crawl queue", about 22:20 to 22:35 UTC:
  `/data/heat/lancet-2026/labour-hours-global` (Discovered, sitemap), `/data/heat/lancet-2026/labour-hours-per-worker`
  (unknown, then Discovered; requested twice by a stray Enter on "Request again"),
  `/data/ghg/climate-trace/by-activity-share` (unknown), `/sources/gdacs` (Discovered),
  `/data/emissions/gcp-2025/fossil-co2-cumulative` (unknown), `/data/electricity/ember/lifecycle-intensity-by-country`
  (Discovered), `/data/heat/lancet-2026/deaths-global` (Discovered), `/sources/noaa-billions` (Discovered),
  `/data/emissions/gcp-2025/fossil-co2-per-capita` (unknown). Not again before 2027-01-03.
- `/data/disasters/noaa-billions/us-cost` (Discovered): "Quota Exceeded" (the tenth request, counting the repeat).
  Stopped there. Tab closed. Once, the extension called the Search Console tab "blocked" mid-batch; a new tab worked.

**Considered and not done.**
- **A check-build guard that each data page carries its dashboard link:** the index is computed from the same nodes
  the build writes, so a guard would restate it. Add one if a later change drops the section unnoticed.
- **Requests for crawled-not-indexed pages** (`/data/ghg/climate-trace/by-subsector`, `/sources/wb-cckp`,
  `/data/farms/faostat-wcad/holdings`): Google read and declined them; a request does not answer that.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the description bet (2026-12-23).

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal; today's
weekly run retired the Lancet 2025 work-hours pages too), and Bing Webmaster Tools' Search Performance by page for
2026-11-30 to 2026-12-03. New: allow the `web-static` launch configuration to start without a prompt, so scheduled
runs can read changed pages at desktop and phone widths.

**Next.** Request `/data/disasters/noaa-billions/us-cost` first, then the remaining unknown data pages by demand
(Lancet 2025 air, drought, rain and smoke pages; net zero; `/sources/iturbide-2020-ar6-regions`,
`/sources/world-weather-attribution`). On 2026-12-23 review the description bet and today's requests. On 2027-01-03
review the "On the dashboard" links: `chapter-view` and `chapter` page views against 45 and 108 in 28 days.

## 2026-12-18 — All 14 pages requested since 2026-12-14 are indexed and OAI-SearchBot stopped fetching payloads; data pages, where most readers land, never link to the dashboard

**Growth.** Seventeen snapshots (no 2026-12-17 run). Google (Search Console's clock, about two days behind): 59
impressions in the last 7 days against 153 (−61%), 1 click against 2. Per day, past the lag, 2026-12-11 to
2026-12-16 read 16, 11, 13, 8, 13 and 8 against 10–29 the week before: a third soft week, on small numbers, with no
site change since 2026-12-04. Bing: 680 impressions against 1,150 (−41%), 8 clicks against 12; its last two days are
blank, so the window is short (28 days: 2,673 impressions, 33 clicks). Every visitor (Web Analytics): 686 visits
against 856 (−20%); this source revises and gaps days (see 2026-12-16), so no fall is claimed on it. Readers who allow
analytics (GA4): 368 sessions against 462 (−20%), 114 engaged against 127 (−10%), 14 engaged from organic search (9,
+56%). ChatGPT referred 372 sessions in 28 days (184 engaged), up from 341 on 2026-12-16. Dashboard views opened beyond a
chapter's first screen: 35 of 1,614 page views in 28 days, 0.03 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 109/114, reference 3/6, dataset 193/220
  (unknown 19, crawled-not-indexed 5, Discovered 3). Dataset +2 net since 2026-12-16: the three requested that day were indexed
  (`/data/gmsl/aviso/rate`, `/data/species/iucn-red-list/threatened-share`, `/data/electricity/ember/clean-share-by-country`). New
  crawled-not-indexed: `/data/land-use/faostat/share-of-land-area` (lastmod 2026-12-13).
- **Sitemap:** Google last read it 2026-12-14 22:12 UTC, after our newest `<lastmod>` (2026-12-13): no resubmission due.
- **Search Console:** the UK footprint cluster still lands on `/sources/defra-uk-carbon-footprint` (80 impressions,
  position 58.6, from 55.8). Ranked and ignored: `/sources/natural-earth` (21 at 29.6).
- **Bing:** 604 pages in its index on 2026-12-17 (571 on 2026-12-15), 0 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 12,525 (+17%), bingbot 634 (+101%), ChatGPT-User 533 (−11%),
  Googlebot 422 (+9%), PerplexityBot 305, Applebot 65, GPTBot 62. ClaudeBot (127, from 12), Amazonbot (177),
  meta-externalagent (97), DuckDuckBot (79), Claude-User (22), YandexBot (9) unverifiable, so not counted as crawling.
- **Readers:** GA4 page views by type in 28 days: dataset 959, source 338, home 99, chapter 89, hub 50, chapter-view 35.
  Top landings `/data/co2/noaa-gml/annual-global` 52, `/data/ev/iea/sales-share` 36, `/sources/un-wpp-2024` 31.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` (no site change, so no build), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Request indexing, 2026-12-14 (10 pages), 2026-12-15 (1), 2026-12-16 (3).** Predicted: indexed within one to three
  days. Happened: all 14 "Submitted and indexed", each crawled within about three hours of its request, and still
  indexed today. **Closed**: fourth to seventeenth cases for "Request indexing buys an index entry here".
- **robots.txt disallows `/*__next.` (2026-12-03, `4ab5289`).** Predicted: OAI-SearchBot's payload fetches (16,044 of
  24,840, 65%) fall to near 0; its HTML fetches hold; ChatGPT referrals do not fall. Happened: 0 `__next.` or `_rsc`
  fetches from any verified crawler in the 7 days to today; OAI-SearchBot's HTML fetches are dataset 3,620 (3,078),
  source 1,716 (3,150), chapter 4,236; ChatGPT referred 372 GA4 sessions in 28 days (306 on 2026-12-14); ChatGPT-User
  533 a week (596 a week before). **Keep.** Source-page fetches halved, but chapters and datasets rose and the
  referrals they feed grew, so no revert.
- **`/zero`'s description (2026-12-04, `c366eb4`).** Indexed (crawled 2026-12-04). 2 impressions in 28 days at
  position 52, so the snippet Google shows was not seen and no effect can be read. **Keep, closed** without a verdict:
  too few impressions to ever judge.

**Read.**
- **The readers land on data pages, and data pages are dead ends into the dashboard.** 959 of 1,614 GA4 page views are
  data pages, most of ChatGPT's 372 sessions land there, and only 35 page views in 28 days opened a dashboard view past
  a chapter's first screen. `web/src/app/(site)/data/[...id]/page.tsx` links to sources, downloads and the citation,
  and never to the chapter view that shows the same indicator (chapters link to data pages through their credit line;
  the reverse link does not exist). An "On the dashboard" link (chapter name and the view's breadcrumb, no prose and no
  number) from each data page to the shallowest view whose node lists the indicator is navigation only, would give
  every ChatGPT reader a way into the story, and is measurable as `chapter-view` page views per data-page session.
- **Why it did not ship today:** the index needs every node of every chapter (`CHAPTERS[slug].ids()` and `.node(id)`),
  and a vitest prototype walking them did not finish in 500 seconds (nor in 10 minutes before that). Doing that walk
  per data page, or even once per build worker, could add minutes to every build. Unbounded cost, so nothing shipped.
  The cheaper root: the build already writes every node as `/dash-data/<chapter>/<id>.json` (the route handler), so
  the index could be written once by the pipeline of that route, or read from those files in a post-step. Time
  `ids()` per chapter first (the prototype printed nothing, so even the first chapter's `ids()` may be the slow part).
- **Google's impressions are soft for a third week while its index grew by 10 data pages in a week.** The newly
  indexed pages have not yet shown impressions; the loss is in the UK footprint cluster's position. Source titles
  review on 2026-12-20 reads it.

**Changes.** None to the site. Snapshot, crawl ledger and this entry only.

**Search Console actions.** None: `list_connected_browsers` returned no Chrome browser, so no requests were made.
The next batch (`/data/ghg/climate-trace/by-activity-share`, `/sources/gdacs`, `/data/emissions/gcp-2025/fossil-co2-cumulative`,
`/data/electricity/ember/lifecycle-intensity-by-country`, `/data/heat/lancet-2026/deaths-global`, `/sources/noaa-billions`,
`/data/emissions/gcp-2025/fossil-co2-per-capita`, `/data/disasters/noaa-billions/us-cost`) waits for the next run with
a connected browser.

**Considered and not done.**
- **The "On the dashboard" link:** above; build cost not yet bounded.
- **Requests for crawled-not-indexed pages** (`/data/ghg/climate-trace/by-subsector`, 106 verified fetches in 7 days,
  `/sources/wb-cckp` 43): Google read and declined them; a request does not answer that.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Claude in Chrome had no connected browser today: open Chrome with the extension on the
account that owns the Search Console property before the next run. Unchanged: redirect retired vintages to their
successors (the 2026-12-06 proposal), and Bing Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** Make the Search Console requests above (stop at the first "Quota Exceeded"). Time `ids()` and `node()` per
chapter, and if an indicator-to-view index can be built once per build cheaply, ship the "On the dashboard" link on
data pages (it does not touch titles or descriptions, so it does not compete with the 2026-12-23 description bet).
On 2026-12-20 review the source titles.

## 2026-12-16 — Google's quota allowed three requests today, not ten; all eleven pages requested since 2026-12-14 are indexed

**Growth.** Sixteen snapshots. Google (Search Console's clock, about two days behind): 94 impressions in the last 7
days against 150 (−37%), 1 click against 2. Per day, 2026-12-11 to 2026-12-15 read 16, 11, 13, 8 and 13 against
10–29 the week before, and the average position moved from about 36–43 to 42–53: a second soft week on small
numbers, past the lag, with no site change since 2026-12-04 to attribute it to. Bing: 662 impressions against 1,154
(−43%), 10 clicks against 7; its last two days are blank, so the window is short. Every visitor (Web Analytics): 590
visits against 819 (−28%), but Cloudflare reports 0 for 2026-12-11 (and for 2026-12-07 in the window before), and
yesterday's run counted 866 for an overlapping window: this source's days are revised and gapped, so no fall is
claimed on it. Readers who allow analytics (GA4): 367 sessions against 443 (−17%), 109 engaged against 138 (−21%), 12
engaged from organic search (9); ChatGPT referred 341 sessions in 28 days (171 engaged). Dashboard views opened beyond
a chapter's first screen: 35 of 1,469 page views in 28 days, 0.03 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1, source 109/114, reference 3/6, dataset 191/220
  (unknown 22, Discovered 3, crawled-not-indexed 4). Dataset +1: `/data/ghg/faostat/by-sector`, requested yesterday,
  crawled 2026-12-15 22:10 UTC and indexed. All ten requested on 2026-12-14 are still indexed.
- **Sitemap:** Google read it 2026-12-14 22:12 UTC, after our newest `<lastmod>` (2026-12-13), so no resubmission.
- **Search Console:** the UK footprint cluster ("average carbon footprint uk" 28 impressions at 96.2, "uk ghg
  emissions" 9 at 22.4) still lands on `/sources/defra-uk-carbon-footprint` (96 impressions, position 55.8). Ranked and
  ignored: `/sources/natural-earth` (24 at 29.8), `/sources/unep-food-waste-index-2024` (23 at 57.8).
- **Bing:** 571 pages in its index on 2026-12-15 (536 on 2026-12-14), 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 10,908 (−13%), bingbot 565 (+137%), ChatGPT-User 529 (−10%),
  Googlebot 412 (+19%), PerplexityBot 285, Applebot 125, GPTBot 58. Amazonbot (175), meta-externalagent (69),
  DuckDuckBot (65), Claude-User (11), YandexBot (9), ClaudeBot (6) unverifiable, so not counted as crawling.
  Unindexed pages by verified fetches: `/data/ghg/climate-trace/by-subsector` 86 (crawled-not-indexed),
  `/data/gmsl/aviso/rate` 36, `/data/species/iucn-red-list/threatened-share` 25, `/sources/wb-cckp` 25
  (crawled-not-indexed), `/data/lcoe/desnz-2025/new-plants-uk` 15 (crawled-not-indexed),
  `/data/electricity/ember/clean-share-by-country` 14, `/data/ghg/climate-trace/by-activity-share` 11,
  `/sources/gdacs` 10.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` (no site change, so no build), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Request indexing for `/data/ghg/faostat/by-sector` (2026-12-15), due 2026-12-18: read early, not closed.**
  Requested about 22:05 UTC, crawled 22:10 UTC, indexed: the fourteenth case. Close on 2026-12-18 if it holds.
- **The 2026-12-14 batch, due 2026-12-17:** all ten still indexed; close tomorrow.

**Read.**
- **The Request indexing quota is not ten a day here.** 10 were accepted on 2026-12-14 (about 22:00 UTC), 1 on
  2026-12-15 (22:05, the second refused), and 3 today (from about 22:05; the fourth refused). That fits a budget of
  roughly 14 over a window longer than a day, not 10 every 24 hours. Plan for about three a day after a full batch,
  most valuable first. A second refused request in the same run (`/sources/gdacs`, after the first refusal) was
  wasted: stop at the first "Quota Exceeded".
- **Google's impressions are soft for a second week while its index grows.** 191 data pages indexed against 183 a
  week ago, and the newly indexed pages have not yet shown impressions. The fall is in the UK footprint cluster's
  position (52 → 56) and in source pages, all under open bets. Read again after the source-title review (2026-12-20).
- **Nothing qualified for a site change.** Every page a signal points at is under an open bet (descriptions to
  2026-12-23, source titles to 2026-12-20, `/zero` to 2026-12-18, robots to 2026-12-17).

**Changes.** None to the site. Snapshot, crawl ledger and this entry only.

**Search Console actions (Claude in Chrome).**
- "Browser 1" had access today (as on 2026-12-15); "Browser 2" was not tried.
- URL Inspection and Request indexing, each "added to a priority crawl queue", 22:06 to 22:10 UTC:
  `/data/gmsl/aviso/rate` (Discovered, referred by `/sources/aviso-gmsl`),
  `/data/species/iucn-red-list/threatened-share` (unknown, no referring page or sitemap detected),
  `/data/electricity/ember/clean-share-by-country` (Discovered, referred by `/energy?v=countries`). Not again before
  2026-12-30.
- `/data/ghg/climate-trace/by-activity-share` and `/sources/gdacs`: "Quota Exceeded". Not requested, so not on the
  14-day clock.
- No sitemap resubmission (Google read it after our newest `<lastmod>`). Tab closed.

**Considered and not done.**
- **Requests for the crawled-not-indexed pages** (`/data/ghg/climate-trace/by-subsector` with 86 verified fetches,
  `/sources/wb-cckp`, `/data/lcoe/desnz-2025/new-plants-uk`): Google read and declined them; a request does not answer
  that. What distinguishes them from their indexed siblings is the next question, after the open bets close.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** still after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal; the
retired heatwave URL 404s to everyone), and Bing Webmaster Tools' Search Performance by page for 2026-11-30 to
2026-12-03.

**Next.** On 2026-12-17: close the 2026-12-14 request bet, review the robots `__next.` bet, then request (stopping at
the first refusal) `/data/ghg/climate-trace/by-activity-share`, `/sources/gdacs`,
`/data/emissions/gcp-2025/fossil-co2-cumulative`, `/data/electricity/ember/lifecycle-intensity-by-country`,
`/data/heat/lancet-2026/deaths-global`, `/sources/noaa-billions`, `/data/emissions/gcp-2025/fossil-co2-per-capita`.
On 2026-12-18 review `/zero`'s description and the 2026-12-15 and 2026-12-16 requests.

## 2026-12-15 — All ten pages requested yesterday were indexed within a day; today's batch stopped at one on Google's quota

**Growth.** Fifteen snapshots. Google (Search Console's clock, about two days behind): 104 impressions in the last 7
days against 143 (−27%), 1 click against 2. Per day, 2026-12-11 to 2026-12-13 read 16, 11 and 13 against 20–29 a
day the week before: those days are past the usual lag, so this is a soft week on small numbers, not yet a drop. No
site change shipped since 2026-12-04 to attribute it to. Bing: 691 impressions against 1,138 (−39%), 9 clicks against
12; its last two days are blank, so the window is short. Every visitor (Web Analytics): 866 visits against 721
(+20%). Readers who allow analytics (GA4): 421 sessions against 410 (+3%), 107 engaged against 146 (−27%), 12 engaged
from organic search (11); ChatGPT referred 327 sessions in 28 days (163 engaged), and Web Analytics counts 186
chatgpt.com and 10 gemini.google.com referrals. Dashboard views opened beyond a chapter's first screen: 35 of 1,386
page views in 28 days, 0.04 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, feed 1/1 (`/events`), source 109/114, reference 3/6, dataset
  190/220 (unknown 21, Discovered 5, crawled-not-indexed 4). Dataset +8 and source +1 since 2026-12-14, all of them
  the requested pages. `/sources/gdacs`, `/sources/noaa-billions`, `/sources/iturbide-2020-ar6-regions`,
  `/data/extremes/igcc-2025/marine-heatwave-days` and `/privacy` moved from unknown to Discovered;
  `/data/gmsl/aviso/rate` from Discovered back to unknown (it flips between reads).
- **Sitemap:** Google read it 2026-12-14 22:12 UTC, after our newest `<lastmod>` (2026-12-13), so no resubmission.
- **Search Console:** the UK footprint cluster still lands on `/sources/defra-uk-carbon-footprint` (101 impressions,
  position 54.8). Ranked and ignored: `/sources/natural-earth` (24 at 29.8), `/sources/unep-food-waste-index-2024` (23
  at 60.7).
- **Bing:** 536 pages in its index on 2026-12-14 (514 on 2026-12-13), 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,041 (−19%), ChatGPT-User 543 (flat), bingbot 540 (+156%),
  Googlebot 405 (+18%), PerplexityBot 296, Applebot 131, GPTBot 60. Amazonbot (175), meta-externalagent (73),
  DuckDuckBot (69), YandexBot (10), Claude-User (8), ClaudeBot (5) unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail, unchanged: no local `web/out` (no site change, so no build), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404).

**Bets reviewed.**
- **Favicon (2026-12-01, `20ebdec`).** Predicted: `/favicon.ico` 404s (838 a week: OAI-SearchBot 819, DuckDuckBot
  19) go to 0. Happened: 0 404s in the 7 days to today; DuckDuckBot fetched it 23 times with 200. **Keep.** Whether
  Google's results show the icon was not checked (no results page read).
- **Request indexing for 10 pages (2026-12-14), due 2026-12-17: read early, not closed.** URL Inspection does not lag:
  all 10 are "Submitted and indexed", each crawled 2026-12-14 22:15 to 2026-12-15 01:37 UTC, within about three
  hours of the request. Fourth to thirteenth cases for "Request indexing buys an index entry here". Close it on
  2026-12-17 if they hold.

**Read.**
- **Requests are the fastest lever Google offers this site, and the quota is the constraint.** The remaining
  unindexed pages ranked by verified crawler fetches (7 days): `/data/ghg/faostat/by-sector` 44,
  `/data/gmsl/aviso/rate` 39, `/data/species/iucn-red-list/threatened-share` 25,
  `/data/electricity/ember/clean-share-by-country` 16, `/data/emissions/gcp-2025/fossil-co2-per-capita` 11,
  `/data/heat/lancet-2026/deaths-global` 11, `/data/ghg/climate-trace/by-activity-share` 10,
  `/data/electricity/ember/lifecycle-intensity-by-country` 9, `/data/emissions/gcp-2025/fossil-co2-cumulative` 9,
  `/data/emissions/gcp-2025/fossil-co2-cumulative-share` 8. That is the next batch, in that order (the Lancet 2025 pages
  are left out while their successors may retire them).
- **Nothing qualified for a site change.** Every page a signal points at is under an open bet (descriptions to
  2026-12-23, source titles to 2026-12-20, `/zero` to 2026-12-18, robots to 2026-12-17).

**Changes.** None to the site. Snapshot, crawl ledger and this entry only.

**Search Console actions (Claude in Chrome).**
- "Browser 2" showed the simmerlist account ("you don't have access to this property") today; "Browser 1" had access.
  The names swap between runs: check the page, not the label.
- URL Inspection and Request indexing, "added to a priority crawl queue", about 22:05 UTC: `/data/ghg/faostat/by-sector`
  (Discovered, referred by `/emissions` and `/emissions?v=ghg-per-person`).
- `/data/gmsl/aviso/rate` (unknown, no referring page or sitemap detected): Request indexing answered "Quota
  Exceeded". Stopped there, about 24 hours after yesterday's 10. The daily cap behaves as a rolling window: run the
  requests early, and stop at the first refusal. Not requested, so it is not on the 14-day clock.
- No sitemap resubmission (Google read it after our newest `<lastmod>`). Tab closed.

**Considered and not done.**
- **Retrying requests later today:** the quota said no; the next run takes the batch above.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** still after the source-title (2026-12-20) and
  description (2026-12-23) bets.
- **Crawled-not-indexed pages** (`/sources/wb-cckp`, `/data/ghg/climate-trace/by-subsector`,
  `/data/farms/faostat-wcad/holdings`, `/data/co2/bereiter-2015/800k`, `/data/lcoe/desnz-2025/new-plants-uk`): Google
  read and declined them; a request does not answer that.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal; the
retired heatwave URL 404s to everyone), and Bing Webmaster Tools' Search Performance by page for 2026-11-30 to
2026-12-03.

**Next.** On 2026-12-16, request the next nine pages from the Read list, first thing in the run. On 2026-12-17 close
the 2026-12-14 request bet and review the robots `__next.` bet, and read Google's per-day impressions for
2026-12-11 onward again. On 2026-12-18 review `/zero`'s description and today's one request.

## 2026-12-14 — The header links got Google to the hubs but not past them: 1 of 25 unknown data pages indexed in 14 days, so ten pages were requested instead

**Growth.** Fourteen snapshots (2026-12-13's was fetched by a run that ended before writing its entry; its snapshot
and crawl ledger are committed with this one). Google (Search Console's clock, about two days behind): 108
impressions in the last 7 days against 155 (−30%), 1 click against 2; 478 impressions and 4 clicks in 28 days.
Bing: 834 impressions in the last 7 days against 1,060 (−21%), 9 clicks against 11; 2,055 impressions and 25 clicks
in 28 days. Both last-7 windows end in reporting-lag days, so the falls are not yet a drop. Every visitor (Web
Analytics): 889 visits in the last 7 days against 673 (+32%), the fourth week of growth. Readers who allow analytics
(GA4): 421 sessions against 402 (+5%), 101 engaged against 138 (−27%), 9 engaged from organic search (11); ChatGPT
referred 306 sessions in 28 days (148 engaged). Dashboard views opened beyond a chapter's first screen: 34 of 1,286
page views in 28 days (23 last run), 0.04 per session.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **The sitemap grew from 343 to 353 URLs** with the weekly run's extreme weather feed (2026-12-13): `/events`, four
  source pages (`gdacs`, `noaa-billions`, `world-weather-attribution`, `iturbide-2020-ar6-regions`) and six data
  pages; `/data/heat/lancet-2025/heatwave-days-vulnerable` (never indexed) left it. All eleven new URLs were unknown to
  Google. Google last read the sitemap 2026-12-11 04:26 UTC, before our newest `<lastmod>` (2026-12-13).
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 108/114, reference 3/6, dataset 182/220 (unknown 27,
  Discovered 7, crawled-not-indexed 4), `/events` 0/1. `/data/farms/faostat-wcad/holdings` went from indexed to
  "Crawled - currently not indexed". Every new page has two or more server-rendered links in the build, and `/events`
  is in the header of all 353.
- **Search Console:** the same shape. The UK footprint cluster lands on `/sources/defra-uk-carbon-footprint` (111
  impressions, position 50.8). Ranked and ignored: `/sources/natural-earth` (25 at 28.8), `/data/ev/iea/sales-share`
  (21 at 14.0), `/sources/unep-food-waste-index-2024` (21 at 65.8), all under open bets.
- **Bing:** 514 pages in its index on 2026-12-13 (493 on 2026-12-11), 3 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,320 (−26%), ChatGPT-User 596 (+23%), bingbot 486 (+157%),
  Googlebot 399 (+25%), PerplexityBot 300, Applebot 114 (63 downloads), GPTBot 83. OAI-SearchBot fetched `/events`
  123 times in its first days. Amazonbot (174), meta-externalagent (89), DuckDuckBot (60), Claude-User (11), YandexBot
  (8), ClaudeBot (5) unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` at audit time, and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404). Sitemap check now counts 353 URLs. The local build needed
`envdash private pull` first: the weekly run added a private export (`events/studies.json`) that the main checkout's
`data-private/` did not have; pulled and hash-verified (12 exports).

**Bets reviewed.**
- **Header links to `/data` and `/sources` (2026-11-30, `9147af2`).** Predicted: Google finds both hubs, then the 25
  data pages it called unknown. Happened: both hubs were indexed on 2026-12-01 (with a request). Of the 25, 1 was
  indexed (`/data/sea-ice-extent/nsidc/arctic-september`, 2026-12-08), 2 are Discovered, 2 were retired by the data
  runs, and 20 are still "URL is unknown", "Referring page: None detected". Google recrawled `/data` only once since
  its first crawl, on 2026-12-13. **Keep** (the links are right and check-build guards them); the discovery prediction
  failed on a two-week clock: a hub's links are found when the hub is recrawled, and Google recrawls an indexed hub
  rarely on this domain.

**Read.**
- **Discovery through links is slow here; requests are fast.** Two cases now (the Lancet source page, 2026-12-10, and
  the header-links bet): a page linked only from indexed pages waits for those pages' next crawl. Promoted to
  PATTERNS.md.
- **Readers keep growing off search.** Web Analytics visits +32% and ChatGPT-User fetches +23% week on week; Google and
  Bing impressions are down in windows that end in lag days. Read Google's per-day series again on 2026-12-16 before
  calling a fall.
- **Nothing qualified for a site change.** Every page a signal points at has an open bet (descriptions to
  2026-12-23, source titles to 2026-12-20, `/zero` to 2026-12-18), and the new pages are already well linked.

**Changes.**
- `93d3e2b` tools/seo: `/events` is read as its own page type, `feed`, instead of `other` (today's snapshot still
  says `other`; the next fetch will not). No site change, so no deploy.

**Search Console actions (Claude in Chrome, Browser 2, which had access).**
- Sitemap resubmitted (`https://environmentdashboard.org/sitemap.xml`): "submitted successfully"; the page then showed
  submitted 2026-12-14, last read 2026-12-10, 343 discovered pages.
- URL Inspection and Request indexing, each "added to a priority crawl queue": `/events` (Discovered, sitemap only),
  `/data/electricity/ember/mix-world` (Discovered, referred by `/sources/ember-yearly`),
  `/data/electricity/ember/mix-by-country` (unknown), `/data/co2/noaa-gml/monthly-mlo` (Discovered, referred by `/`),
  `/data/species/iucn-red-list/threatened-count` (unknown), `/sources/iucn-red-list-gbif` (unknown),
  `/data/disasters/noaa-billions/us-count` (Discovered), `/data/heat/lancet-2026/heatwave-days-vulnerable` (unknown),
  `/data/heat/lancet-2026/deaths-climate-share` (Discovered), `/data/hot-days-35c/wb-cckp/era5` (Discovered). Chosen
  by demand (ChatGPT-User and OAI-SearchBot fetches of each) and newness. Not again before 2026-12-28. Tab closed.

**Considered and not done.**
- **Requests for the other 26 unknown or Discovered pages** (GCP cumulative CO2, Lancet 2025 air and heat pages, net
  zero, the other new source pages): over today's cap of 10; next, by demand, once this batch is read on 2026-12-17.
- **Crawled-not-indexed pages** (`/sources/wb-cckp`, `/data/ghg/climate-trace/by-subsector`,
  `/data/farms/faostat-wcad/holdings`): Google read them and declined; a request does not answer that. Read what
  distinguishes them before acting.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id; the retired heatwave URL
404s to everyone); and Bing Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** On 2026-12-15 review the favicon bet (`/favicon.ico` 404s). On 2026-12-16 read Google's per-day impressions
past the lag. On 2026-12-17 review today's 10 requests and the robots `__next.` bet, then request the next 10 unknown
pages by demand.

## 2026-12-12 — Crawls rose for every verified search crawler while Google's index held still; a quiet day with no change

**Growth.** Twelve snapshots. Google (Search Console's clock, about two days behind): 141 impressions in the last 7
days against 133 (+6%), 2 clicks against 1; 514 impressions and 5 clicks in 28 days. Bing: 925 impressions in the
last 7 days against 923 (flat), 5 clicks against 13; 1,848 impressions and 18 clicks in 28 days. Its last two days
read near zero, which is reporting lag. Every visitor (Web Analytics): 855 visits in the last 7 days against 652
(+31%). Readers who allow analytics (GA4, live since 2026-11-29, still filling): 441 sessions in 7 days against 385
(+15%), 115 engaged against 122 (−6%), 8 engaged from organic search (11 before); ChatGPT referred 277 sessions in 28
days (134 engaged). Dashboard views opened beyond a chapter's first screen: 23 of 1,110 page views in 28 days (23
last run), still 0.03 per session. Of GA4's page views, 687 are data pages and 51 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 108/110, reference 3/6, dataset 183/215 (all
  unchanged). Dataset unknown 25, discovered 4, crawled-not-indexed 3. The only moves are between-read churn:
  `/data/electricity/ember/clean-share-by-country` and `/data/gmsl/aviso/rate` Discovered → unknown,
  `/data/electricity/ember/lifecycle-intensity-by-country` and `/privacy` unknown → Discovered. Google read the
  sitemap 2026-12-11 04:26 UTC, after our newest `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster ("average carbon footprint uk" 28 impressions at
  92.4, "carbon footprint uk average" 14 at 88.3, "uk ghg emissions" 9 at 21.7) lands on
  `/sources/defra-uk-carbon-footprint` (116 impressions, position 52.9). Ranked and ignored: `/data/ev/iea/sales-share`
  (25 at 9.0), `/sources/natural-earth` (24 at 29.7), `/sources/unep-food-waste-index-2024` (23 at 66.6),
  `/sources/nsidc-sea-ice-index` (20 at 37.8), all under open bets.
- **Bing:** 493 pages in its index on 2026-12-11 (479 on 2026-12-10), 1 crawl error, 102 crawled that day.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,354 (19,565 the 7 before, −42%; the robots rule's bet reads on
  2026-12-17), ChatGPT-User 615 (+39%), Googlebot 419 (+35%), bingbot 352 (+52%), PerplexityBot 334 (+21%), Applebot
  107 (65 of them downloads), GPTBot 67. Amazonbot (180), meta-externalagent (112), DuckDuckBot (84), ClaudeBot (12),
  Claude-User (12) unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (404, no redirect). No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **Crawling is up, indexing is not.** Googlebot (+35%) and bingbot (+52%) fetched more this week than any week in
  the series, mostly dataset pages, yet Google's dataset count has sat at 183/215 for six runs. Whether the extra
  Googlebot fetches reach the 25 unknown data pages is the header-links bet's question; read it whole on 2026-12-14.
- **Readers keep growing off search.** Web Analytics visits +31% and ChatGPT-User fetches +39% week on week;
  Google's engaged organic sessions are 8 against 11 (small numbers). The growth is still ChatGPT and direct arrivals
  on data pages.
- **Nothing qualified for a site change.** Every page a signal points at has an open bet: data pages (descriptions,
  to 2026-12-23), source pages (titles, to 2026-12-20), the hubs' unknown data pages (header links, to 2026-12-14).

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions.** None. No page is new or changed since the last run, Google read the sitemap after our
newest `<lastmod>`, and requests for the unknown data pages wait for the header-links bet. Chrome was not opened.

**Considered and not done.**
- **Request indexing for threatened-count and the other unknown data pages:** after the header-links review on
  2026-12-14.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id; the retired heatwave URL
404s to everyone); and Bing Webmaster Tools' Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** Tomorrow (Sunday) the weekly data run may move `<lastmod>` dates: if so, check Google reads the sitemap after
them and resubmit if not. On 2026-12-14 review the header-links bet (dataset index state against 180/215 and 25
unknown at ship); if threatened-count and other ChatGPT-fed data pages are still unknown, request up to 10 of them.
On 2026-12-15 review the favicon bet.

## 2026-12-11 — `/sources/lancet-countdown-2026` was indexed the night after its request, a third case; a quiet day with no change

**Growth.** Eleven snapshots. Google (Search Console's clock, about two days behind): 149 impressions in the last 7
days against 129 (+16%), 2 clicks against 1; 547 impressions and 5 clicks in 28 days. Bing: 824 impressions in the
last 7 days against 843 (−2%), 4 clicks against 13; 1,667 impressions and 17 clicks in 28 days. Every visitor (Web
Analytics): 848 visits in the last 7 days against 647 (+31%). Readers who allow analytics (GA4, live since
2026-11-29, still filling): 434 sessions in 7 days against 348 (+25%), 121 engaged against 107 (+13%), 9 engaged
from organic search (10 before); ChatGPT referred 268 sessions in 28 days (129 engaged). Dashboard views opened
beyond a chapter's first screen: 23 of 1,061 page views in 28 days (21 last run), still 0.03 per session. Of GA4's
page views, 660 are data pages and 50 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 108/110 (107), reference 3/6, dataset 183/215
  (unchanged). `/sources/lancet-countdown-2026` is "Submitted and indexed", crawled 2026-12-11 01:18 UTC, the night
  after yesterday's request. Dataset unknown 24, discovered 5, crawled-not-indexed 3; `/data/electricity/ember/mix-world`,
  `/data/heat/lancet-2026/deaths-global` and `/privacy` flipped back to unknown and `/data/ghg/faostat/by-sector` to
  Discovered, the usual between-read churn. Google read the sitemap 2026-12-11 04:26 UTC, after our newest
  `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster ("average carbon footprint uk" 27 impressions at
  92.1, "carbon footprint uk average" 14 at 88.3, "uk ghg emissions" 9 at 21.7) lands on
  `/sources/defra-uk-carbon-footprint` (117 impressions, position 52.5). Ranked and ignored: `/data/ev/iea/sales-share`
  (25 at 9.0), `/sources/natural-earth` (24 at 29.8), `/sources/unep-food-waste-index-2024` (24 at 67.6),
  `/sources/nsidc-sea-ice-index` (20 at 35.0), all under open bets.
- **Bing:** 479 pages in its index on 2026-12-10 (469 on 2026-12-09), 0 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 10,657 (22,820 the 7 before, −53%; the robots rule's bet reads on
  2026-12-17), ChatGPT-User 600 (+32%), Googlebot 389 (+5%), PerplexityBot 354 (+39%), bingbot 308 (+23%), Applebot
  95 (9 before; 60 of them downloads), GPTBot 70. meta-externalagent (338), Amazonbot (178), DuckDuckBot (83),
  ClaudeBot (13), Claude-User (12) unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global`, which now answers 404 (the edge copy has expired, as expected). No
change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **Request indexing bought an index entry a third time.** `/sources/lancet-countdown-2026` sat "Discovered" for four
  days with two indexed pages linking to it and "Referring page: None detected"; requested on 2026-12-10, indexed by
  01:18 UTC on 2026-12-11. PATTERNS.md updated with the third case and the counter-lesson: a link from an indexed page
  is found only when that page is recrawled.
- **Readers keep growing off search.** Web Analytics visits +31% and ChatGPT-User fetches +32% week on week; Google's
  engaged organic sessions are flat (9 against 10, small numbers). The growth is ChatGPT and direct arrivals on data
  pages.
- **Nothing qualified for a site change.** Every page a signal points at has an open bet: data pages (descriptions, to
  2026-12-23), source pages (titles, to 2026-12-20), the hubs' unknown data pages (header links, to 2026-12-14).

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions.** None. No page is new or changed since the last run, Google read the sitemap today after
our newest `<lastmod>`, and requests for the unknown data pages wait for the header-links bet. Chrome was not opened.

**Considered and not done.**
- **Request indexing for threatened-count and the other unknown data pages:** after the header-links review on
  2026-12-14.
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id; the retired heatwave URL now
404s to everyone, so its ranking is being lost); and Bing Webmaster Tools' Search Performance by page for 2026-11-30
to 2026-12-03.

**Next.** On 2026-12-14 review the header-links bet (dataset index state against 180/215 and 25 unknown at ship); if
threatened-count and other ChatGPT-fed data pages are still unknown, request up to 10 of them. On 2026-12-15 review the
favicon bet.

## 2026-12-10 — `/sources/lancet-countdown-2026` was still not indexed four days after its two linking pages were, and Google saw no referring page; indexing requested, no site change

**Growth.** Ten snapshots. Google (Search Console's clock, about two days behind): 143 impressions in the last 7 days
against 123 (+16%), 1 click against 1; 546 impressions and 4 clicks in 28 days. Bing: 743 impressions in the last 7
days against 720 (+3%), 5 clicks against 12; 1,463 impressions and 17 clicks in 28 days. Every visitor (Web
Analytics): 816 visits in the last 7 days against 631 (+29%). Readers who allow analytics (GA4, live since
2026-11-29, still filling): 411 sessions in 7 days against 309 (+33%), 115 engaged against 95 (+21%), 6 engaged from
organic search (10 before); ChatGPT referred 253 sessions in 28 days (124 engaged). Dashboard views opened beyond a
chapter's first screen: 21 of 973 page views in 28 days (17 last run), still 0.03 per session. Of GA4's page views,
606 are data pages and 48 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 183/215 (unchanged).
  Dataset unknown 23, discovered 6, crawled-not-indexed 3. `/data/electricity/ember/lifecycle-intensity-by-country`
  and `/data/ghg/faostat/by-sector` flipped back from Discovered to unknown, as URL Inspection does between reads.
  Google read the sitemap 2026-12-06 22:18 UTC, after our newest `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster ("average carbon footprint uk" 26 impressions at
  91.8, "carbon footprint uk average" 14 at 88.3, "uk ghg emissions" 9 at 21.7, "how much co2 does the uk produce
  each year" 5 at 16.2) lands on `/sources/defra-uk-carbon-footprint` (115 impressions, position 52.3). Ranked and
  ignored: `/data/ev/iea/sales-share` (31 at 7.2), `/data/food/faostat/livestock-ch4-by-animal` (26 at 1.3),
  `/sources/unep-food-waste-index-2024` (21 at 69.2), all under open bets.
- **Bing:** 469 pages in its index on 2026-12-09 (459 on 2026-12-08), 0 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,096 (24,891 the 7 before, −55%; the robots rule's bet reads on
  2026-12-17), ChatGPT-User 622 (+35%), Googlebot 372 (+3%), PerplexityBot 359 (+45%), bingbot 280 (+12%), GPTBot 98,
  Applebot 60. meta-externalagent (338), Amazonbot (180), DuckDuckBot (96), Claude-User (11), ClaudeBot (10)
  unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (origin 404, no redirect). No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **A link from two indexed pages was not enough in four days.** `/sources/lancet-countdown-2026` is "Discovered -
  currently not indexed" in the inspection tool (the API read it as unknown today), never crawled, and URL Inspection
  shows "Referring page: None detected", though both `/data/heat/lancet-2026/*` pages link to it and were indexed on
  2026-12-06. Google has not recrawled those two pages since, so it has not yet seen their links. A link is found
  when the linking page is recrawled, not when it is indexed.
- **Readers keep growing off search.** Web Analytics visits +29% and ChatGPT-User fetches +35% week on week, while
  Google's engaged organic sessions are 6 against 10 (small numbers). The growth is ChatGPT and direct arrivals on
  data pages.
- **Nothing qualified for a site change.** Every page a signal points at has an open bet: data pages (descriptions,
  to 2026-12-23), the UK footprint source page (source titles, to 2026-12-20), the hubs' unknown data pages (header
  links, to 2026-12-14).

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions (Claude in Chrome, Browser 2, which had access).** URL Inspection and Request indexing for
`/sources/lancet-countdown-2026` ("added to a priority crawl queue"). Not again before 2026-12-24 unless it changes.
No sitemap resubmission: Google read it after our newest `<lastmod>`. Tab closed.

**Considered and not done.**
- **Requests for arctic-september's siblings and threatened-count:** wait for the header-links bet (2026-12-14).
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id); and Bing Webmaster Tools'
Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** On 2026-12-11 read whether `/sources/lancet-countdown-2026` was crawled and indexed (a third case for the
Request-indexing pattern, or a counter-case). From 2026-12-11 the retired heatwave URL should answer 404 to everyone.
On 2026-12-14 review the header-links bet; if threatened-count is still unknown, request it.

## 2026-12-09 — Readers rose a third week on week and three Ember and CO2 data pages moved to Discovered; every signal still sits under an open bet, so no change

**Growth.** Nine snapshots. This run started at 22:23 UTC on 2026-12-09, the same UTC date as the last run's file, so
it replaced `2026-12-09.json` with a fuller read of the same day. Google (Search Console's clock, about two days
behind): 128 impressions in the last 7 days against 118 (+8%), 2 clicks against 0; 548 impressions and 4 clicks in
28 days. Bing: 708 impressions in the last 7 days against 513 (+38%), 6 clicks against 10; 1,221 impressions and 16
clicks in 28 days. Every visitor (Web Analytics): 805 visits in the last 7 days against 592 (+36%), with 2026-12-09
the highest day in the series. Readers who allow analytics (GA4, live since 2026-11-29): 378 sessions in 7 days
against 243 (+56%), 124 engaged against 67 (+85%), 8 engaged from organic search (7 before); ChatGPT referred 234
sessions in 28 days (115 engaged). Dashboard views opened beyond a chapter's first screen: 17 of 872 page views in 28
days (16 last run), still 0.03 per session. Of GA4's page views, 540 are data pages and 47 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 183/215 (unchanged).
  Dataset unknown 21 (24), discovered 8 (5), crawled-not-indexed 3. The three that moved from "URL is unknown" to
  Discovered are `/data/co2/noaa-gml/monthly-mlo`, `/data/electricity/ember/mix-world` and
  `/data/heat/lancet-2026/deaths-global` (the first and last have flipped between the two states before). Google read
  the sitemap 2026-12-06 22:18 UTC, after our newest `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster ("average carbon footprint uk" 25 impressions at 91.5,
  "carbon footprint uk average" 14 at 88.3, "uk ghg emissions" 9 at 21.7) lands on
  `/sources/defra-uk-carbon-footprint` (115 impressions, position 52.2). Ranked and ignored at positions 1.4–7.1:
  livestock methane, EV sales share, the FAOSTAT source page, CCKP ERA5, all under the description bet.
- **Bing:** 459 pages in its index on 2026-12-08 (448 on 2026-12-07), 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 12,601 (25,863 the 7 before, −51%; the robots rule's bet reads on
  2026-12-17), ChatGPT-User 583 (+17%), PerplexityBot 360 (+43%), Googlebot 347 (−11%), bingbot 221 (−18%), GPTBot 87,
  Applebot 15. meta-externalagent (336), Amazonbot (180), ClaudeBot (150), DuckDuckBot (93), Claude-User (13)
  unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (origin 404, no redirect). No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **Readers grew, and not from search.** Web Analytics visits +36% and GA4 engaged sessions +85% week on week, while
  Google's engaged organic sessions are 8 against 7. The growth is ChatGPT referrals and direct arrivals on data
  pages (`/data/co2/noaa-gml/annual-global` 219 visits in 28 days, arctic-september 117, the FAOSTAT food-loss page
  110). GA4 is still in its first weeks, so its rise is partly the property filling; Web Analytics' is not.
- **Discovery is moving under the header-links bet.** Three unknown data pages became Discovered, none indexed yet.
  This is the bet's own measurement; read it whole on 2026-12-14, not page by page.
- **`/sources/lancet-countdown-2026` is still Discovered**, three days after the two pages that link to it were
  indexed. A link from two freshly indexed pages has not been enough yet; read again on 2026-12-10 as planned.
- **Nothing qualified for a change.** Every page a signal points at has an open bet: data pages (descriptions, to
  2026-12-23), the UK footprint source page (source titles, to 2026-12-20), the hubs' unknown data pages (header
  links, to 2026-12-14).

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions.** None. No page is new or changed since the last run, Google read the sitemap after our
newest `<lastmod>`, and requests for the unknown data pages wait for the header-links bet. Chrome was not opened.

**Considered and not done.**
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** after the source-title (2026-12-20) and
  description (2026-12-23) bets, which both touch it.
- **Request indexing for `/sources/lancet-countdown-2026`:** one more day of the link-only test, as planned.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id); and Bing Webmaster Tools'
Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** On 2026-12-10 read `/sources/lancet-countdown-2026`; if still Discovered, request it. From 2026-12-11 the
retired heatwave URL should answer 404 to everyone. On 2026-12-14 review the header-links bet; if threatened-count is
still unknown, request it.

## 2026-12-08 — Arctic September sea ice was indexed without a request; every other signal sits under an open bet, so no change

**Growth.** Nine snapshots (today's is filed as `2026-12-09.json`: the script dates it in UTC, and this run started
at 01:23 UTC). Google (Search Console's clock, about two days behind): 118 impressions in the last 7 days against
118 the 7 before (flat), 2 clicks against 0; 538 impressions and 4 clicks in 28 days. Bing: 522 impressions in the
last 7 days against 513 (+2%), 5 clicks against 10; 1,035 impressions and 15 clicks in 28 days. Every visitor (Web
Analytics): 582 visits in the last 7 days against 592 (−2%). Readers who allow analytics (GA4, live since
2026-11-29): 284 sessions in 7 days against 243 (+17%), 109 engaged against 67 (+63%), 7 engaged from organic search
(7 before); ChatGPT referred 218 sessions in 28 days (110 engaged). Dashboard views opened beyond a chapter's first
screen: 16 of 775 page views in 28 days (11 last run), 0.03 per session. Of GA4's page views, 477 are data pages and
43 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 183/215 (182 last run).
  The new one is `/data/sea-ice-extent/nsidc/arctic-september`, "URL is unknown" to indexed with no request: the
  second most visited page, reached from the hubs the header-links bet made crawlable. Dataset unknown 24,
  discovered 5, crawled-not-indexed 3. Four data pages and `/privacy` moved from unknown to Discovered; two
  (`/data/co2/noaa-gml/monthly-mlo`, `/data/heat/lancet-2026/deaths-global`) moved back from Discovered to unknown,
  which URL Inspection does between reads. Google read the sitemap 2026-12-06 22:18 UTC, after our newest
  `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster ("average carbon footprint uk" 25 impressions at 91.5,
  "uk ghg emissions" 9 at 21.7) lands on `/sources/defra-uk-carbon-footprint` (114 impressions, position 52.6), not
  on the indexed `/data/footprint/defra/per-capita`. Ranked and ignored at positions 1.4–7.1: livestock methane,
  EV sales share, FAOSTAT, CCKP ERA5, all under the description bet.
- **Bing:** 448 pages in its index on 2026-12-07 (438 on 2026-12-06), 1 crawl error.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 11,334 (25,863 the 7 before, −56%; the robots rule's bet reads
  on 2026-12-17), ChatGPT-User 505 (+1%), Googlebot 320 (−18%), PerplexityBot 318 (+26%), bingbot 194 (−28%),
  GPTBot 85, Applebot 12. meta-externalagent (334, up from 93), ClaudeBot (150), Amazonbot (134), DuckDuckBot (84)
  unverifiable, so not counted as crawling.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (origin 404, no redirect). No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **A hub link got a page indexed without asking.** arctic-september was one of the 27 "unknown" data pages the
  header-links bet measures, and one of the two ChatGPT-fed pages the last run chose not to request so the bet stays
  readable. It is now indexed on its own. One page is not the bet's answer; read the rest on 2026-12-14.
  `/data/species/iucn-red-list/threatened-count` is still unknown.
- **Nothing qualified for a change.** Every page a signal points at has an open bet: data pages (descriptions, to
  2026-12-23), the UK footprint source page (source titles, to 2026-12-20), the hubs' unknown data pages (header
  links, to 2026-12-14). Web Analytics visits are flat week on week while GA4's engaged sessions rose; GA4 is still
  filling its first weeks, so that is not read as growth in understanding yet.

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions.** None. No page is new or changed since the last run, Google read the sitemap after our
newest `<lastmod>`, and requests for the unknown data pages wait for the header-links bet. Chrome was not opened.

**Considered and not done.**
- **Retitling `/data/footprint/defra/per-capita` for the UK cluster:** the source-title bet (to 2026-12-20) and the
  description bet (to 2026-12-23) both touch these pages; after those.
- **Request indexing for `/sources/lancet-countdown-2026`** (still Discovered): the test of whether a link from two
  indexed pages is enough; read again on 2026-12-10 as planned.
- **Request indexing for `/status`, `/accessibility`, `/privacy`:** reference pages nobody searches for; not worth a
  request.

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id); and Bing Webmaster Tools'
Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** On 2026-12-10 read `/sources/lancet-countdown-2026`'s state. From 2026-12-11 the retired heatwave URL should
answer 404 to everyone. On 2026-12-14 review the header-links bet; if threatened-count is still unknown, request it.

## 2026-12-07 — Both Lancet 2026 heatwave pages were indexed within a day of the request; a quiet day with no change

**Growth.** Eight snapshots. Google (Search Console's clock, about two days behind): 141 impressions in the last 7
days against 109 the 7 before (+29%), 2 clicks against 0; 611 impressions and 4 clicks in 28 days. Bing: 762
impressions and 8 clicks in the last 7 days against 161 and 5, still almost all from 2026-11-30 to 2026-12-03.
Every visitor (Web Analytics): 661 visits in the last 7 days against 529 (+25%). Readers who allow analytics (GA4,
live since 2026-11-29, so its week-on-week is still the property's age): 372 sessions in 7 days, 127 engaged, 11
engaged from organic search; ChatGPT referred 189 sessions in 28 days (94 engaged). Dashboard views opened beyond a
chapter's first screen: 11 of 645 page views in 28 days (7 last run), still 0.02 per session. Of GA4's page views,
416 are data pages and 30 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 182/215 (180 yesterday:
  both `/data/heat/lancet-2026/heatwave-days-global` and `-countries` are "Submitted and indexed", crawled
  2026-12-06 22:18 UTC, the evening of the request). Dataset unknown 27, discovered 3, crawled-not-indexed 3.
  `/sources/lancet-countdown-2026` is "Discovered - currently not indexed". Google read the sitemap 2026-12-06
  22:18 UTC, after our newest `<lastmod>` (2026-12-06).
- **Search Console:** the same shape. The UK footprint cluster lands on `/sources/defra-uk-carbon-footprint` (114
  impressions, position 51.9). Ranked and ignored at positions 1.7–5.9: livestock methane (2 pages), FAOSTAT, EV
  sales share, CCKP ERA5, all under the description bet.
- **Bing:** 438 pages in its index on 2026-12-06 (427 on 2026-12-05), 0 crawl errors (2 before).
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 15,328 (27,566 the 7 before, −44%; 5,793 of them `__next.`
  payloads, 38%, against 65% before the robots rule, and the window still holds 2026-12-01 to 12-03), ChatGPT-User
  493 (−14%), Googlebot 324, PerplexityBot 312 (+16%), bingbot 190, GPTBot 81, Applebot 11. meta-externalagent
  (243), ClaudeBot (150), Amazonbot (138), DuckDuckBot (96) unverifiable.

**Audit.** 17 pass, 2 warnings, 0 fail: no local `web/out` (no build today), and the retired
`/data/heat/lancet-2025/heatwave-days-global` (origin 404, no redirect). A plain fetch still gets the edge's cached
200 copy, as expected until about 2026-12-11. No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **Request indexing bought an index entry, twice now.** Both Lancet 2026 pages went from "URL is unknown" to indexed
  the same evening they were requested, as the two hubs did on 2026-12-01. Unlike simmerlist's thin venue pages,
  this site's pages are being taken when asked. Promoted to PATTERNS.md.
- **Readers land on pages Google does not know.** `/data/sea-ice-extent/nsidc/arctic-september` is the second most
  visited page (136 visits in 28 days, Web Analytics) and `/data/species/iucn-red-list/threatened-count` the seventh
  (71), both "URL is unknown to Google": ChatGPT sends their readers. They are among the 27 the header-links bet
  measures on 2026-12-14, so no request today (as decided on 2026-12-01). If the bet shows them still unknown, they
  are the first to request.
- `/favicon.ico` answers 200; the crawl log's 83 OAI-SearchBot 404s in the window are not dated within it, and the
  bet is read on 2026-12-15.

**Changes.** None to the site. The signals snapshot, the crawl log and this entry are committed.

**Search Console actions.** None. No page is new or changed since yesterday's requests, and Google read the sitemap
after our newest `<lastmod>`. Chrome was not opened.

**Considered and not done.**
- **Request indexing for arctic-september and threatened-count:** would leave the header-links bet unreadable; after
  2026-12-14.
- **Request indexing for `/sources/lancet-countdown-2026`** (Discovered): it is linked from the two pages just indexed,
  so this is the test of whether a link from an indexed page is enough. Read again on 2026-12-10.
- **The data-page → dashboard link:** still waits for the description bet (2026-12-23).

**Asks for the owner.** Unchanged: redirect retired vintages to their successors (the 2026-12-06 proposal: the
pipeline fills `superseded_by`, the build writes a `_redirects` 301 for each retired id); and Bing Webmaster Tools'
Search Performance by page for 2026-11-30 to 2026-12-03.

**Next.** On 2026-12-10 read `/sources/lancet-countdown-2026`'s state. From 2026-12-11 the retired heatwave URL should
answer 404 to everyone. On 2026-12-14 review the header-links bet; if arctic-september and threatened-count are still
unknown, request them.

## 2026-12-06 — The weekly data run retired an indexed, cited page with no redirect; the audit now says so

**Growth.** Seven snapshots. Google (Search Console's clock, about two days behind): 125 impressions in the last 7
days against 108 the 7 before (+16%), 1 click against 0; 623 impressions and 4 clicks in 28 days. Bing: 843
impressions and 13 clicks in 28 days, all from 2026-11-30 to 2026-12-03, none since. Every visitor (Web Analytics):
660 visits in the last 7 days against 559 (+18%). Readers who allow analytics (GA4, live since 2026-11-29, so its
week-on-week is the property's age): 386 sessions in 7 days, 123 engaged, 11 engaged from organic search; ChatGPT
referred 168 sessions in 28 days (80 engaged). Dashboard views opened beyond a chapter's first screen: still the same
7, of 569 page views (0.02 per session). Of GA4's page views, 368 are data pages and 23 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 180/215 (181
  yesterday: the retired page below left the sitemap; unknown 23 → 26, which includes its two new successors).
  Google read the sitemap on 2026-12-05 09:25 UTC, before today's data refresh moved 47 `<lastmod>` dates to
  2026-12-06.
- **Search Console:** the same shape. The UK footprint cluster still lands on `/sources/defra-uk-carbon-footprint`
  (111 impressions, position 51.4). Ranked and ignored at positions 1.7–4.4: livestock methane (2 pages), EV sales
  share, FAOSTAT, CCKP ERA5, all under the description bet.
- **Bing:** 427 pages in its index on 2026-12-05 (414 on 2026-12-03), 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 16,558 (24,594 the week before, −33%; the robots rule shipped
  2026-12-03, judged 2026-12-17), ChatGPT-User 469 (−5%), Googlebot 326, PerplexityBot 298 (+37%), bingbot 232,
  GPTBot 83, Applebot 9. meta-externalagent (241), ClaudeBot (150), Amazonbot (123), DuckDuckBot (85) unverifiable.

**Audit.** 17 pass, 1 warning (no local `web/out`), 0 fail at the start. With the new check: 17 pass, 2 warnings,
0 fail. The new warning is the finding below.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **An indexed, cited page was retired.** Today's weekly data run (`f225233`) moved the Lancet Countdown heatwave
  series to the 2026 report, a method change, so the 2025 ids were retired rather than spliced and their pages
  removed. `/data/heat/lancet-2025/heatwave-days-global` was "Submitted and indexed" by URL Inspection, ranked at
  position 9, and was a ChatGPT landing page this week. Its successor, `/data/heat/lancet-2026/heatwave-days-global`,
  is a new URL that Google does not know yet. The old URL's origin answers 404, but the edge still serves a copy
  cached two days ago (`Age` about 172,000 seconds, `s-maxage` 604,800), so a plain fetch sees 200 with the same title
  as the new page until it expires. `/data/heat/lancet-2025/heatwave-days-countries` was not indexed, so it costs
  nothing.
- This will happen at every vintage rotation that changes method: the pipeline's `superseded_by` field exists in the
  indicator model but is never filled, and nothing maps a retired page to its successor.

**Changes.**
- `171f7e9` the audit's new `dropped indexed URLs` check: every URL any committed snapshot called indexed that is
  no longer in the live sitemap warns, unless it answers a permanent redirect to a sitemap page. It asks with a
  query string so the answer comes from the deployment, not an edge copy. A test covers the snapshot reading.
  tools/seo pytest (17) and ruff passed. No change to `web/`, so no deploy.

**Search Console actions (Claude in Chrome, Browser 2, which had access).** URL Inspection and Request indexing for
`/data/heat/lancet-2026/heatwave-days-global` and `/data/heat/lancet-2026/heatwave-days-countries` (both "URL is
unknown to Google"; both "added to a priority crawl queue"). Not again before 2026-12-20 unless they change.
Resubmitted `https://environmentdashboard.org/sitemap.xml` (last read 2026-12-05, before today's `<lastmod>`
dates): "submitted successfully". A domain property needs the full URL; `sitemap.xml` alone is refused. The
`/search-console/inspect?…&id=` deep link answers 404: use the inspection bar. Tab closed.

**Considered and not done.**
- **A `_redirects` rule from the retired page to its successor.** It is the fix, but the mapping is the data
  routine's knowledge (which id supersedes which), and redirecting a retired indexed page is on the ask-first list.
  Put to the owner below.
- **Requesting indexing for the retired URL:** it 404s at the origin; nothing to request.
- **The data-page → dashboard link:** still waits for the description bet (2026-12-23).

**Asks for the owner.**
- **Redirect retired vintages to their successors.** Proposal: the pipeline fills `superseded_by` when it retires
  an indicator (here `heat.lancet-2025.heatwave-days-global` → `heat.lancet-2026.heatwave-days-global`, and the
  same for `-countries`), keeps a record of retired ids in `data/`, and the web build writes a Cloudflare Pages
  `web/public/_redirects` (or `out/_redirects`) line, `301`, for each, with check-build requiring one for every
  retired id. The new audit check then passes. This touches `pipeline/` and `data/`, so it is the weekly routine's
  work or the owner's call.
- Bing: 843 impressions and 13 clicks over 2026-11-30 to 2026-12-03, then none. Bing Webmaster Tools' Search
  Performance by page would say what showed. Unchanged ask.

**Next.** Watch the audit's `dropped indexed URLs` line: the old heatwave URL's edge copy should expire by about
2026-12-11 (it then serves 404 to everyone). From about 2026-12-08 read whether the two lancet-2026 pages are
crawled. On 2026-12-14 review the header-links bet.

## 2026-12-05 — The Pages report's 547 "not indexed" are mostly downloads and raw snapshots, not pages; a quiet day with no change

**Growth.** Six snapshots. Google (Search Console's clock, about two days behind): 118 impressions in the last 7 days
against 105 the 7 before (+12%), 1 click against 0; 673 impressions and 4 clicks in 28 days. Bing: 513 impressions and
10 clicks in the last 7 days against 0, all from 2026-11-30 to 2026-12-02, none since. Every visitor (Web Analytics):
651 visits in the last 7 days against 581 (+12%). Readers who allow analytics (GA4, live since 2026-11-29, so no
previous week): 370 sessions, 114 engaged, 10 engaged from organic search; ChatGPT referred 151 sessions (71 engaged).
Dashboard views opened beyond a chapter's first screen: still the same 7, now of 513 page views (0.02 per session).
Of GA4's 513 page views, 333 are data pages and 22 chapters.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 181/215 (unknown
  25 → 23, discovered 6 → 8, crawled-not-indexed 3). Google read the sitemap on 2026-12-05 09:25 UTC, after our
  newest `<lastmod>`.
- **Search Console:** unchanged shape. The UK footprint cluster ("average carbon footprint uk" 22 at 90.8, "carbon
  footprint uk average" 12 at 88.5, "uk ghg emissions" 8 at 21.1) lands on `/sources/defra-uk-carbon-footprint`
  (107 impressions, position 50.9). Ranked and ignored at positions 1.6–4.1: the same livestock methane, EV sales
  share, FAOSTAT, CCKP and per-capita pages, all under the description bet.
- **Bing:** 414 pages in its index on 2026-12-03, 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 19,553, ChatGPT-User 448, Googlebot 314, PerplexityBot 276,
  bingbot 232, GPTBot 84, Applebot 13. meta-externalagent (277), ClaudeBot (143), Amazonbot (121), DuckDuckBot (67)
  unverifiable. OAI-SearchBot per day: 1,526 on 2026-12-04 and 1,241 on 2026-12-05, against 2,470–3,429 a day from
  2026-11-30 to 2026-12-03: the first days after the robots.txt rule. Not judged before 2026-12-17. ChatGPT-User held
  (70 and 67 a day).

**Audit.** 17 pass, 1 warning (no local `web/out`), 0 fail at the start; 18 pass after a local build (the live sitemap matches it). No change since the last run.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- **Search Console Pages report (web UI, last updated 2026-11-29):** 300 indexed, 547 not indexed. Reasons:
  crawled-not-indexed 414, alternate with proper canonical 96 (the `?v=` drill-downs, as intended), discovered 35,
  404 1, redirect 1. Of the first 250 crawled-not-indexed examples, all but 7 are `/data/v1/indicators/*.csv|json`
  downloads, `/data/v1/geo/index.json` or `files.environmentdashboard.org/raw/*.zst` snapshots: open-data files, not
  pages, so their not being indexed is the expected state. The 7 pages (`/data/co2/noaa-gml/annual-global`, `/data`,
  `/sources`, `/data/co2/bereiter-2015/800k`, `/sources/wb-cckp`, `/data/ghg/climate-trace/by-subsector`,
  `/data/lcoe/desnz-2025/new-plants-uk`) are mostly indexed now by URL Inspection; the report is a week old. Nothing
  to fix: the 547 is not a quality signal about our pages.
- **The one 404** is `/cdn-cgi/l/email-protection`. Cloudflare's Email Address Obfuscation rewrites the contact
  address on `/about` and `/accessibility` into a link to that path, which answers 404. Readers still see the address
  (the decode script is same-origin, allowed by the CSP). Harmless to readers; a crawler artifact.
- **Understanding is the weak number.** Readers land on data pages (333 of 513 GA4 page views; ChatGPT sends them
  there), and a data page has no link to the dashboard view that shows its indicator. The 7 views opened beyond a
  chapter's first screen have not moved in five runs. A "shown on the dashboard" link from each data page to the
  shallowest node whose `indicators` include it (a selection, no computation) is the best candidate for the next bet.

**Changes.** None to the site. The signals snapshot and crawl log are committed with this entry.

**Search Console actions (Claude in Chrome, Browser 2, which had access).** Read the Pages report: the overview, the
crawled-not-indexed list (250 of 414 examples) and the 404 detail. No Request indexing (no page is new or changed),
no sitemap resubmit (read today, after our newest `<lastmod>`). Tab closed.

**Considered and not done.**
- **The data-page → dashboard link** (above). It changes the body of all 216 data pages, which are under the
  description bet until 2026-12-23; new body text near the top could change the snippet Google picks, and the two
  could not be told apart. Ship it after that review.
- **Keeping crawlers off `/data/v1/*` downloads:** they are open data that Dataset markup points to; Googlebot spent
  26 of its 314 fetches there this week. Not worth blocking.
- **Anything on the UK footprint cluster:** the source-title bet runs to 2026-12-20.

**Asks for the owner.**
- Bing: 513 impressions and 10 clicks over 2026-11-30 to 2026-12-02, then none. Bing Webmaster Tools' Search
  Performance by page for those days would say what showed. Unchanged ask.
- Optional, low value: Cloudflare's Email Address Obfuscation (Scrape Shield) is on and produces the one 404 in
  Search Console (`/cdn-cgi/l/email-protection`). Turning it off would print the address as plain text; leaving it
  costs nothing but the report line.

**Next.** On 2026-12-14 review the header-links bet. From about 2026-12-08 check OAI-SearchBot's `__next.` paths in the
7-day aggregate. After 2026-12-23, take the data-page → dashboard link as the next bet, measured by GA4 chapter-view
page views from sessions that land on a data page.

## 2026-12-04 — A quiet day: `/zero`'s description now fits in a search result, and nothing else qualified

**Growth.** Five snapshots. Google (Search Console's clock, about two days behind): 119 impressions in the last 7 days
against 99 the 7 before (+20%), 1 click against 0; 671 impressions and 5 clicks in 28 days. Bing: 513 impressions and
10 clicks in the last 7 days against 0, on three days (2026-11-30 to 2026-12-02), then none. Every visitor (Web
Analytics): 643 visits in the last 7 days against 586 (+10%). Readers who allow analytics (GA4, live since
2026-11-29, so it has no previous week): 329 sessions, 102 engaged, 10 engaged from organic search; ChatGPT referred
129 sessions (63 engaged). Dashboard views opened beyond a chapter's first screen: still the same 7, now of 464 page
views (0.02 per session). Crawler week-on-week rises are still mostly the crawl log filling.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. The 7-day
compare still has no snapshot from 2026-11-27; compared with 2026-12-03 by hand.
- **Index coverage:** unchanged. chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 181/215
  (unknown 25, discovered 6, crawled-not-indexed 3). Sitemap last read 2026-12-01 11:32 UTC, after our newest
  `<lastmod>`.
- **Search Console:** the UK footprint cluster grows slowly ("average carbon footprint uk" 21 impressions at 91,
  "uk ghg emissions" 8 at 21, "uk carbon emissions" 6 at 29), still landing on `/sources/defra-uk-carbon-footprint`
  (106 impressions, position 50.5). Ranked and ignored at positions 1.6–4.1: the same livestock methane, EV sales
  share, FAOSTAT, CCKP and per-capita pages, all under the description bet.
- **Bing:** 414 pages in its index on 2026-12-03 (402 on 2026-12-02), 2 crawl errors.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 22,818, ChatGPT-User 461, Googlebot 372, PerplexityBot 255,
  bingbot 253, GPTBot 76, Applebot 9. ClaudeBot (144), Amazonbot (122), DuckDuckBot (79) unverifiable.
  OAI-SearchBot per day: 2,982 / 3,429 / 2,470 / 2,914 from 2026-11-30 to 2026-12-03, against 3,600–5,000 the week
  before. The robots rule shipped on 2026-12-03, so the 7-day path aggregate cannot show its effect yet.
- **Web Analytics referrers, 28 days:** Gemini 10, Perplexity 2, ChatGPT 2; www.bing.com 41, www.google.com 38.

**Audit.** 17 pass, 2 warnings, 0 fail at the start (`/zero`'s 250-character description; no local `web/out`).
After the deploy: 18 pass, 0 warnings, 0 fail. Deploy and CI for `6434f2f` succeeded.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- Nothing new asks for a page or a page type. Every page Google shows us for is under an open bet, so the day's
  work was the one known defect with no bet on it.
- The Search Console Overview (web UI) reads "547 not indexed pages, 300 indexed". The Pages report counts every
  URL Google has seen, including `?v=` drill-downs that canonicalise to their chapter, so it is not comparable with
  URL Inspection's 303 of 343 sitemap URLs. Worth a read of its reasons on a later run before anyone acts on it.

**Changes.**
- `c366eb4` `/zero`'s description: 250 → 158 characters ("Emissions by activity from Bill Gates's How to Avoid
  a Climate Disaster, and his questions on cement, power, space and cost. Every number links to its source."). It
  had been the only description over 165, cut before its last sentence in results. No number, no `<lastmod>` move
  (the page's content is unchanged), so IndexNow sent nothing. typecheck, lint, 242 tests and build passed
  (check-build ok, 343 sitemap URLs). A head-only change, so no preview: checked `web/out/zero.html`.
- `6434f2f` the signals snapshot and crawl log.

**Search Console actions (Claude in Chrome, Browser 2, which had access).** URL Inspection for `/zero`: indexed;
Request indexing → "added to a priority crawl queue". Not again before 2026-12-18 unless it changes. No sitemap
resubmit (read after our newest `<lastmod>`). Tab closed.

**Considered and not done.**
- **Anything on the UK footprint cluster:** the source-title bet runs to 2026-12-20.
- **Requesting indexing for the 25 unknown data pages:** still the header-links bet's measurement (2026-12-14).
- **Acting on the Pages report's 547 "not indexed":** read its reasons first; most are likely `?v=` duplicates with
  a canonical, which is the intended state.

**Asks for the owner.**
- Bing: 513 impressions and 10 clicks over three days (2026-11-30 to 2026-12-02), then none. Bing Webmaster Tools'
  Search Performance by page for those days would say what showed. Unchanged ask.

**Next.** On 2026-12-14 review the header-links bet. Before that: check OAI-SearchBot's `__next.` fetches in the
7-day paths once the window is past 2026-12-03 (from about 2026-12-08), and read the Search Console Pages report's
reasons for the 547 not-indexed URLs.

## 2026-12-03 — Two thirds of OAI-SearchBot's crawl was RSC payloads no reader or answer uses; robots.txt now keeps it off them

**Growth.** Four snapshots. Google (Search Console's clock, about two days behind): 108 impressions in the last 7 days
against 93 the 7 before (+16%), 0 clicks in both; 669 impressions and 5 clicks in 28 days. Bing: 325 impressions and
5 clicks in the last 7 days against 0, on two days (2026-11-30 and 2026-12-01). Every visitor (Web Analytics): 623
visits in the last 7 days against 582 (+7%). Readers who allow analytics (GA4, live since 2026-11-29, so its "+∞" is
the property's age, not growth): 279 sessions, 79 engaged, 7 engaged from organic search; ChatGPT referred 101
sessions (49 engaged). Dashboard views opened beyond a chapter's first screen: 7 of 394 page views (0.03 per
session), the same 7 as on 2026-12-01 while page views doubled. Crawler week-on-week rises are still the crawl log
filling, not growth.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. No snapshot
from 7 days ago exists yet (first was 2026-11-30), so no printed delta; compared with 2026-12-02 by hand.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110, reference 3/6, dataset 181/215 (unchanged;
  "unknown" 24 → 25, "discovered" 7 → 6). Not indexed outside datasets: `/status`, `/accessibility`,
  `/sources/iucn-red-list-gbif` unknown; `/privacy`, `/sources/lancet-countdown-2026` discovered;
  `/sources/wb-cckp` crawled, not indexed. Sitemap last read 2026-12-01 11:32 UTC, after our newest `<lastmod>`.
- **Search Console:** the UK footprint cluster is unchanged (`/sources/defra-uk-carbon-footprint` 100 impressions,
  position 49; "average carbon footprint uk" 19 at 90). Ranked and ignored at positions 1.5–3.7: the livestock
  methane pages, `/data/ev/iea/sales-share`, `/sources/faostat`, `/data/temp/wb-cckp/era5-annual-absolute`,
  `/data/ghg-per-capita/edgar-2026/by-country`, `/data/ghg/faostat/per-capita`. All under the description bet.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 24,840, ChatGPT-User 458, Googlebot 360, bingbot 251,
  PerplexityBot 248, GPTBot 42, Applebot 19. ClaudeBot (143), Amazonbot (121), DuckDuckBot (70) unverifiable.
  Bing's own crawl stats: 402 in its index on 2026-12-02.
- **Favicon:** OAI-SearchBot still logged 549 `/favicon.ico` 404s in the 7-day aggregate, which is mostly from before
  the 2026-12-01 deploy; production answers 200 (checked with curl, `cf-cache-status: REVALIDATED`). Judge on
  2026-12-15 as planned.

**Audit.** 17 pass, 2 warnings, 0 fail at the start (deployed build had no local `web/out`). After the deploy: 18
pass, 1 warning (`/zero`'s 250-character description), 0 fail. Deploy and CI for `e309439` succeeded.

**Bets reviewed.** None due (next: 2026-12-14, header links).

**Read.**
- OAI-SearchBot's 24,840 verified fetches split: 16,044 (65%) `__next.*.txt` RSC payloads, 8,796 everything else.
  Each chapter's `__next._tree.txt` and `__next.!…__PAGE__.txt` were fetched about 500 times a week, as often as the
  chapter HTML. No other crawler fetched a single payload (Googlebot 0 of 360, bingbot 0 of 251, ChatGPT-User 0
  of 458). The pattern is now seen on three runs here and on simmerlist; its PATTERNS.md entry is updated.
- The open question from 2026-11-30 was whether a crawler's render needs the payloads. It does not: every built HTML
  page carries its payload inline (`self.__next_f.push`) and references no `__next.` file. The files serve client
  prefetch and navigation only, and browsers do not read robots.txt, so readers are unaffected.
- OAI-SearchBot recrawls the 10 chapter and home pages about 500 times a week each, while each data page gets about
  14. Whether freed budget moves to data and source pages is what the bet measures.

**Changes.**
- `4ab5289` robots.txt: `Disallow: /*__next.` in the `*` group and in each named AI crawler group (a named group
  replaces `*` for that crawler). check-build fails if any group lacks it or any HTML page references a payload file.
  typecheck, lint, 242 tests and build passed (check-build ok, 343 sitemap URLs). Not a visible change, so no
  preview: checked `web/out/robots.txt` (12 groups, all with the rule) and production `/robots.txt` after the
  deploy. No `<lastmod>` moved, so IndexNow sent nothing.
- `e309439` the signals snapshot and crawl log.

**Search Console actions.** None, and Chrome was not opened. The sitemap was read after our newest `<lastmod>`, no page
URL is new or changed (robots.txt is not a page), and the four pages requested on 2026-12-02 are not to be requested
again before 2026-12-16.

**Considered and not done.**
- **`/zero`'s 250-character description.** Still the only long one; one sitewide change a day. Next quiet run.
- **Requesting indexing for the 25 unknown data pages:** still the header-links bet's measurement (2026-12-14).
- **Excluding RSC payloads per crawler** (only OAI-SearchBot). Every group gets the same rule: no crawler needs them,
  and one rule is simpler to keep and to check.

**Asks for the owner.**
- Bing: 325 impressions and 5 clicks over two days, then none. A look at Bing Webmaster Tools' Search Performance by
  page for 2026-11-30 and 2026-12-01 would say what showed. Unchanged from yesterday's ask.

**Next.** On 2026-12-14 review the header-links bet. Check in the crawl log that OAI-SearchBot's `__next.` fetches have
dropped after its next robots.txt read (a few days), and that nothing else in its paths turned 4xx. A quiet run before
then can take `/zero`'s description.

## 2026-12-02 — Data pages' search snippets now say what the data measures; Bing shows us for the first time

**Growth.** Three snapshots. Google (Search Console's clock, about two days behind): 109 impressions in the last 7
days against 97 the 7 before (+12%), 0 clicks in both; 803 impressions and 5 clicks in 28 days. Bing: 161
impressions and 5 clicks in the last 7 days against 0, all on one day, the first Bing impressions this routine has
seen. Every visitor (Web Analytics): 586 visits in the last 7 days against 576 (+2%). Readers who allow analytics
(GA4, four days of data): 198 sessions, 51 engaged, 4 engaged from organic search; ChatGPT referred 60 sessions
(26 engaged). Dashboard views opened beyond a chapter's first screen: 7 of 282 page views (0.04 per session), flat
in count while page views grew, so the ratio fell. Crawler week-on-week percentages are still the crawl log filling
(it starts 2026-11-30), not growth.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics. No snapshot
from 7 days ago exists yet, so no printed delta; compared with 2026-12-01 by hand.
- **Index coverage:** chapter 9/9, home 1/1, hub 2/2, source 107/110 (unchanged), reference 3/6, dataset 181/215
  (unchanged; "unknown" 23 → 24, "discovered" 7, "crawled, not indexed" 3). The sitemap was last read 2026-12-01
  11:32 UTC, after our newest `<lastmod>` (2026-11-29).
- **Search Console, the reader demand:** a cluster of UK queries ("average carbon footprint uk" 18 impressions at
  position 89, "carbon footprint uk average" 11 at 89, "uk ghg emissions" 7 at 21, "how much co2 does the uk
  produce each year" 5 at 16, about 80 impressions in all) lands on `/sources/defra-uk-carbon-footprint` (98
  impressions, position 49), not on `/data/footprint/defra/per-capita` (4 impressions, position 40), which is the page
  that answers it. Google last crawled the source page on 2026-10-25, before its retitle, and the per-capita page on
  2026-11-14.
- **Ranked and ignored:** 14 pages with at least 20 impressions and no click; 10 are data pages at positions 1.2–4.8
  (`/data/ev/iea/sales-share` 82, `/data/land-use/faostat/share-of-land-area` 81,
  `/data/food/faostat/livestock-ch4-by-animal` 80). Their visible queries are still mostly API hosts and file names.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 25,687, ChatGPT-User 498, Googlebot 387, bingbot 268,
  PerplexityBot 241, GPTBot 53, Applebot 19. Bing's own crawl stats: 402 pages in its index on 2026-12-01.
- **Favicon:** production serves `/favicon.ico` 200. The crawl breakdown is a 7-day aggregate, still mostly from
  before the 2026-12-01 deploy (OAI-SearchBot `/favicon.ico`: 664 404, 1 200), so it cannot show the drop yet.

**Audit.** 17 pass, 2 warnings, 0 fail at the start (the deployed-build warning cleared after a local build). After
the deploy the description-length warning read 9 pages at 166–174 characters, though no data description is over
161. The audit counted the escaped attribute (`&#x27;` as six characters). Fixed (`e1f124d`); the only long
description is now `/zero` (250). The earlier Kulp–Strauss and FAOSTAT warnings were the same artefact. Final: 18
pass, 1 warning, 0 fail; Deploy and CI for `772aeee` succeeded.

**Bets reviewed.** None due (next: 2026-12-14).

**Read.**
- Every data page's description was "<title>: the data, where it comes from (<producer>), every step applied, and
  its licence." sliced at 158 characters: the per-capita page's ended "data produced by t". It repeated the title and
  never said what the data measures. That is one plausible reason ten data pages at positions 1–5 get no clicks,
  and Bing, which now shows us, leans on the meta description more than Google does.
- The UK cluster is the clearest sign of real readers asking a question the data answers. The source page that
  ranks for it is under the open source-title bet (review 2026-12-20), so it is not touched.

**Changes.**
- `f75a3aa` Data page descriptions are the dataset's own plain-words description (`provenance.description`, the
  page's lede, from `data/`), cut at a word boundary within 160 characters with an ellipsis, never ending on a
  number or a word like "per". 192 of 215 are cut. typecheck, lint, 242 tests and build passed (check-build ok, 343
  sitemap URLs). Checked in `web/out` and on production with curl. A head-only change, so no preview was started.
  No `<lastmod>` moved, so IndexNow sent nothing.
- `e1f124d` tools/seo: the audit unescapes meta values before measuring them (with a test).

**Search Console actions (Claude in Chrome).** Only "Browser 1" was connected today, and it did have access to the
property, so device names are not a stable guide: check access, not the name. Sitemaps page: last read 2026-12-01,
Success, 343 pages, so no resubmit. Indexing requested, after the deploy, for `/data/footprint/defra/per-capita`,
`/data/ev/iea/sales-share`, `/data/land-use/faostat/share-of-land-area` and
`/data/food/faostat/livestock-ch4-by-animal` (all indexed; "added to a priority crawl queue"). Not again before
2026-12-16 unless they change. The Overview page also flagged `/data/food/faostat/livestock-ch4-by-animal` with 94%
fewer impressions than usual.

**Considered and not done.**
- **Leading the description with the latest value** ("10.2 tonnes … in 2023"). For indicators with many places,
  `latest` is one entity's value and the description would show a number without naming the place. Not done.
- **Title + lede** to keep every description unique. Titles run up to 175 characters, which leaves no room for the
  lede. So six pairs share one description (the five CCKP country/region projections and Sweden's total and by-area
  footprint), because their ledes differ only after 160 characters. Their titles are distinct. If Search Console
  ever flags them, the fix is in the ledes (pipeline metadata, the weekly routine's work).
- **Retitling or relinking `/sources/defra-uk-carbon-footprint`** for the UK cluster: open source-title bet until
  2026-12-20.
- **Shortening `/zero`'s description** (250 characters): a second change on a day that already changed 215 pages.
- **Robots rule for RSC payloads:** still not decided. Ship it on a day with no other sitewide change.

**Asks for the owner.**
- Bing now shows impressions (161, 5 clicks, all on one day). A look in Bing Webmaster Tools at which queries and
  pages they were would say whether it is the start of real Bing traffic or a one-day test. The API's query rows
  are in today's snapshot if you want them without the UI.

**Next.** On 2026-12-14 review the header-links bet. Before then, a quiet run could take the `/zero` description or
the RSC robots question, not both. Watch whether the UK queries shift to `/data/footprint/defra/per-capita` after its
recrawl.

## 2026-12-01 — Both hubs are indexed a day after the header links and the indexing requests; the site gets a favicon

**Growth.** Two snapshots now, so the per-day series are still mostly the sources' own histories. Google (Search
Console's clock, about two days behind): 100 impressions in the last 7 days against 94 the 7 before (+6%), 0 clicks in
both; 889 impressions and 5 clicks in 28 days. Bing: 0 impressions in 28 days. Every visitor (Web Analytics): 527
visits in the last 7 days against 569 (-7%). Readers who allow analytics (GA4, three days of data): 104 sessions, 31
engaged, 3 engaged from organic search; ChatGPT referred 43 sessions (17 engaged). Dashboard views opened beyond a
chapter's first screen: 7 of 172 page views (0.07 per session). The crawler "+400% to +1000%" week-on-week numbers in
growth.py are the crawl log filling (it starts 2026-11-30), not growth.

**Signals.** All six sources ok: search_console, index_coverage, ga4, bing, cloudflare, web_analytics.
- **Index coverage:** hub 2/2 (was 0/2), dataset 181/215 (was 180; "unknown" 25 → 23), source 107/110, reference
  3/6, chapter 9/9, home 1/1. Not indexed outside datasets: `/accessibility`, `/privacy`, `/status` and
  `/sources/iucn-red-list-gbif` are unknown; `/sources/lancet-countdown-2026` discovered and `/sources/wb-cckp` crawled,
  both not indexed. The sitemap was read 2026-12-01 11:32 UTC, after our newest `<lastmod>`.
- **Search Console:** the same ranked-and-ignored pages at positions 1–4 with no clicks: `/data/ev/iea/sales-share`
  (100 impressions), `/data/food/faostat/livestock-ch4-by-animal` (100), `/data/land-use/faostat/share-of-land-area`
  (82), `/sources/faostat` (69). Their visible queries are still the IEA and World Bank API hosts and FAOSTAT file
  names: developers, not our readers. UK footprint and emissions queries sit at positions 16–90.
- **Crawlers, IP-verified, 7 days:** OAI-SearchBot 28,347, ChatGPT-User 538, Googlebot 431, bingbot 287,
  PerplexityBot 244, GPTBot 54, Applebot 40. `/favicon.ico` answered 404 to OAI-SearchBot 819 times and to DuckDuckBot
  (unverifiable) 19 times. OAI-SearchBot's RSC payloads are still about as frequent as each chapter's HTML (570–770 a
  week each).

**Audit.** 17 pass, 2 warnings, 0 fail before the change; 18 pass, 1 warning after the deploy (`deployed build` now
passes). Unchanged: the same 8 descriptions over 165 characters. Deploy and CI for `20ebdec` succeeded, and
production serves `/favicon.ico` (200, image/vnd.microsoft.icon) and `/icon.svg` (200).

**Bets reviewed.** None due. The header-links bet (2026-11-30, review 2026-12-14) already shows hubs 2/2. That cannot
be credited to the links alone, because indexing was requested for both hubs the same morning.

**Read.**
- Search Console's own Pages report (Chrome, read only): 300 indexed, 547 not indexed across every URL Google knows,
  not just the sitemap. 411 are "Crawled - currently not indexed", and the examples are mostly the open-data
  downloads (`/data/v1/indicators/*.csv` and `.json`), which are not meant to rank. Also 96 "Alternate page with proper
  canonical tag" (the `?v=` drill-downs, as designed), 38 discovered, 1 404 and 1 redirect. Manual actions: none.
  Security issues: none.
- The favicon is the one gap the data names that has a root fix and no open bet competing with it: 838 404s a week,
  and the search results that do show us (Google, DuckDuckGo) draw a placeholder beside the listing.

**Changes.**
- `20ebdec` `app/favicon.ico` (16, 32 and 48 pixel PNG entries) and `app/icon.svg`: the header's ten-stripe Mark,
  a decorative motif and not data. Next emits both icon links on every page. typecheck, lint, test and build passed
  (check-build ok, 343 sitemap URLs). The preview pane was declined for this unattended run, so it was checked in
  `web/out` (both files present, both `<link rel="icon">` in the HTML) and then on production with curl after the
  deploy.

**Considered and not done.**
- **Request indexing for the 23 unknown data pages.** They are what the header-links bet measures on 2026-12-14, so
  requesting them now would leave that bet unreadable, and per PATTERNS.md a request buys a crawl, not an index entry.
  The three requested this morning are not to be requested again before 2026-12-15.
- **Disallowing the RSC payloads in robots.** One change a day, and it still needs a render check (does Googlebot's
  render of a chapter need `__next.*.txt`?). Next candidate.
- **noindex on `/data/v1/*` downloads.** They are crawled and not indexed, which is the right outcome already, and
  noindex does not stop the crawl. Nothing to gain.
- **Sitemap resubmit.** Google read it today, after our newest `<lastmod>`.

**Search Console actions (Claude in Chrome, Browser 2).** Read only: Manual actions (none), Security issues (none) and
the Pages report reasons (above). No indexing requests and no sitemap resubmit today.

**Asks for the owner.**
- Bing still shows 0 impressions in 28 days while bingbot made 287 verified fetches in 7. A look at Bing Webmaster
  Tools' URL inspection for `/` and `/data/co2/noaa-gml/annual-global` would say whether Bing indexed anything.

**Next.** Confirm `/favicon.ico` 404s drop to 0 in the crawl log. Then the RSC robots question: render a chapter with
the payloads blocked and decide.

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
