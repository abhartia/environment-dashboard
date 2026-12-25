# Patterns

Things that have been true more than once. The routine promotes a finding here when it has seen it twice; a single
observation stays in the worklog. Each pattern says where it was learned, so a later run can check it still holds.

## Inherited from the sibling sites

These were learned the expensive way on simmerlist.com, wadecv.com and gigabiome.com, which run the same kind of
routine. They are here because they cost those routines weeks. Confirm each one on this site before leaning on it.

- **A missing source is not a zero.** Routines have read an unconfigured or failed source as "no traffic". Every
  script here reports `unconfigured` and `error` distinctly, and growth.py prints gaps, not zeros.
- **Rolling totals rise on a young site because the window is filling.** simmerlist read
  130 → 243 → 372 → 566 rolling impressions as growth, when most of it was the window. Read per-day series.
- **Index coverage before impressions.** simmerlist's audit was all green, with record impressions, while 0 of 25
  sampled venue pages were indexed. Impressions cannot see pages Google declined.
- **The Sitemaps API's `indexed` count is not an index count.** wadecv found it reporting 0 for a sitemap whose URLs
  URL Inspection called indexed. Use URL Inspection per URL, and `lastDownloaded` to see whether Google has read
  the current sitemap.
- **Request indexing buys a crawl, not an index entry.** On simmerlist, 100 of 149 requested pages were crawled and
  0 were indexed.
- **A user agent is a claim, not an identity.** wadecv found most of its "Googlebot" and "GPTBot" rows were its own
  verification crawls and a credential scanner wearing those names. Count crawlers by IP against their published
  ranges.
- **Resubmitting unchanged URLs to IndexNow teaches Bing to ignore you.** simmerlist posted about 5,000
  already-sent URLs a day for twelve days. bingbot went from reading 812 of 857 new pages in a day to 0 of 68.
  Submit a URL once per real change.
- **Your own verification pollutes a small site's analytics.** On wadecv, one day of the operator verifying
  production was 17 of the month's 39 pageviews and every funnel event the property had recorded. Opt the browser
  out (`?envdash_analytics=off`) and record any production check.
- **Build-time variables fail silently.** A `NEXT_PUBLIC_*` value set without a rebuild produces no tag and no
  error. simmerlist lost weeks of analytics this way. The audit checks both tags on the live site.
- **Unregistered GA4 custom dimensions are unreadable.** wadecv's event parameters were invisible for months
  because none was registered in the property. Register a parameter before relying on it.
- **Thin generated pages get a domain demoted.** simmerlist was demoted and then evicted from Google's index as
  scaled content in August 2026, and had to cut its sitemap from tens of thousands of URLs to about a thousand.
  wadecv noindexed 103 thin guides after a sitewide drop. Publish fewer, substantial pages.
- **One link from the home page beats the sitemap for AI discovery.** A wadecv page linked only from the sitemap
  stayed unfetched by ChatGPT, and one footer link from `/` got it fetched within hours. OAI-SearchBot fetched new
  pages in about 32 minutes, while Googlebot took days.
- **llms.txt was never fetched by an answer engine** on simmerlist. Keep it accurate, but it is not a lever.
- **Next.js RSC prefetches can eat a crawler's budget.** On simmerlist, 84% of OAI-SearchBot's requests were
  `?_rsc=` fetches, until robots disallowed `/*_rsc=`. This site's static export prefetches the same way
  (`/about/__next._tree.txt?_rsc=…`), so check the crawler paths for them before assuming either way.
- **5xx errors during deploys made Google cut its crawl rate** on simmerlist, and no other crawler reacted.
- **Verifying the build is not verifying the deployed system.** wadecv's redirect passed every local check and never
  fired in production. After a deploy, check the real origin.

## Learned here

- **A link that is only in a client-loaded menu does not exist for crawlers.** On 2026-11-30 `/data` and `/sources`
  were "unknown to Google" while every page's menu linked them: the sheet is fetched on first open. Count inbound
  links in the built HTML (`web/out`), not in the components. check-build now requires the hub links.
- **The simmerlist RSC pattern holds here, and only OAI-SearchBot follows it** (seen 2026-11-30, 2026-12-01,
  2026-12-03): it fetches each chapter's `__next.*.txt` payloads about as often as its HTML, 16,044 of its 24,840
  verified fetches in the 7 days to 2026-12-03 (65%), while Googlebot, bingbot and ChatGPT-User fetched none. The
  built HTML carries each page's payload inline, so no crawler needs the files. robots.txt disallows `/*__next.`
  since 2026-12-03 (`4ab5289`), and check-build guards the rule.
- **Search Console's Pages report is not a count of our pages** (seen 2026-12-04, 2026-12-05). Its "not indexed"
  (547 on 2026-11-29) counts every URL Google has seen: `?v=` drill-downs with a canonical (96), and `/data/v1/*`
  CSV and JSON downloads and `files.environmentdashboard.org/raw/*.zst` snapshots (nearly all of the 414
  crawled-not-indexed). It also updates about weekly. For our pages, read URL Inspection per sitemap URL
  (`index_coverage`), never this total.
- **Here, Request indexing has bought an index entry, not just a crawl** (seen 2026-12-01 for `/data` and
  `/sources`, 2026-12-07 for both `/data/heat/lancet-2026/*` pages, 2026-12-11 for `/sources/lancet-countdown-2026`, 2026-12-15 for all 10 of the 2026-12-14 batch, 2026-12-21 for all 9 of the 2026-12-20 batch, 2026-12-24 for all 8 of the 2026-12-23 batch, 2026-12-25 for all 4 of the 2026-12-24 batch, each crawled and indexed
  within about three hours):
  "URL is unknown" or "Discovered" to indexed within a day of the request. The last one had sat four days linked from
  two indexed pages with "Referring page: None detected": a link is found only when the linking page is recrawled, so
  a new page linked only from freshly indexed pages may wait. The inherited simmerlist pattern (a crawl, not an entry) was about thin pages on a demoted domain. Keep
  requests to pages that are new, changed or newly linked, at most 10 a day, and never while a bet measures the same
  pages' discovery.
- **A link from an indexed page is found only when that page is recrawled, and Google recrawls slowly here** (seen
  2026-12-10 for `/sources/lancet-countdown-2026`, 2026-12-14 for the header-links bet: 1 of 25 data pages linked from
  the indexed `/data` hub was indexed in 14 days, and `/data` was recrawled once, on 2026-12-13). Server-rendered links
  are still required (they are what makes a request stick and what other crawlers follow), but for Google, a new page
  needs a Request indexing to arrive within days.
- **Google's Request indexing quota is about 14 over a few days here, not 10 every day** (seen 2026-12-15 and
  2026-12-16): after 10 accepted on 2026-12-14, it accepted 1 the next day and 3 the day after, each run refused from
  the next request on. The same shape again on 2026-12-20 (9 pages
  accepted, the next refused) and 2026-12-21 (none accepted), so often nothing the day after a full batch.
  Two days after that batch, on 2026-12-22, it accepted 9 again (8 pages, one twice) and on 2026-12-23, the very next day, 8 more: the day after is not always empty (2026-12-24, a third day running, accepted all 4 asked). An "Oops! Something went wrong" is not the quota: both times it was a 7.2 MB page. Run requests early, most valuable first, and stop at the first "Quota Exceeded".
