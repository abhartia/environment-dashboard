# SEO operations

Tooling for the environmentdashboard.org SEO routine, ported from gigabiome's. The runbook the routine follows is
[PLAYBOOK.md](PLAYBOOK.md); its memory is [worklog/](worklog/). This file covers the mechanics and the one-time
setup.

Everything here is committed, in a public repo: scripts, the worklog and the data snapshots. Snapshots hold
aggregates only: counts, page paths, referring hosts, countries, and the search queries Search Console reports (it
withholds rare ones itself). Never an IP address, a visitor id or anything typed into the site. Secrets never touch
the repo or the disk: they are read from Secret Manager when a script needs them, as whoever is signed in to
gcloud's application default credentials. The repo names no Google Cloud project. `ENVDASH_SECRETS_PROJECT` says
which one holds the secrets, and the routine's prompt sets it.

| Script | What it does |
|---|---|
| `fetch_signals.py` | Pulls every source into `data/signals/<date>.json` and prints the digest. **Step one of every run.** |
| `seo_audit.py` | Checks the live site for deploy-level regressions. No credentials. |
| `growth.py` | Per-day series, understanding and leading indicators from the snapshots on disk. No network. **Last step of every run.** |
| `web/scripts/indexnow.mjs` | Runs in the web deploy: tells IndexNow only the URLs that are new or whose `<lastmod>` moved. |

Run everything from the repo root with uv. The project lives in `tools/seo/` and has its own lockfile:

```bash
uv run --project tools/seo tools/seo/fetch_signals.py --compare 7
uv run --project tools/seo tools/seo/seo_audit.py
uv run --project tools/seo tools/seo/growth.py
uv run --project tools/seo pytest -q tools/seo/tests
```

## Sources

| Source | Answers | Needs |
|---|---|---|
| `search_console` | Google queries, pages, clicks, impressions; totals from the `date` breakdown | the reader account, Full user on the property |
| `index_coverage` | Google's verdict on **every** sitemap URL (URL Inspection), and when it last read the sitemap | the same |
| `ga4` | Visitors who allow analytics: engaged sessions, landing pages, dashboard views opened, referrers, AI assistants | the reader account, Viewer on the GA4 property |
| `bing` | Bing queries, pages, traffic and crawl stats. Bing also feeds Copilot, DuckDuckGo and ChatGPT search | secret `bing-webmaster-api-key` |
| `cloudflare` | Requests per day, and crawler fetches per family, IP-checked against each crawler's published ranges | secret `cloudflare-api-token-envdash-analytics` |
| `web_analytics` | Every visitor, cookieless: page loads, visits, referrers, countries (the Web Analytics beacon) | the same token |

A source whose secret or setting does not exist reports `unconfigured`, and one that fails reports `error` with the
reason. Neither is ever a zero. `fetch_signals.py` exits 1 when none of Search Console, Bing, Web Analytics and GA4
answered: a blind run.

**GA4 and Web Analytics count different people.** Web Analytics counts everyone and needs no consent. GA4 counts
only visitors who allow it (EEA, UK and Swiss time zones are asked; elsewhere it is on unless turned off), so its
numbers are a sample with engagement detail. Never add them together.

**Crawl data must be pulled often.** Cloudflare's free plan keeps the request log for only a few days, so each run
folds that day's crawler counts into `data/crawl.json`, the only long series of crawling the site has. A gap in runs
longer than the retention is a permanent gap in that series.

## One-time setup (owner)

### 0. This machine: sign in once

```bash
gcloud auth application-default login
gcloud auth application-default set-quota-project <secrets project>
```

Store a secret by running the `gcloud secrets create` line, pasting the value, pressing Enter and ending input
(Ctrl+Z then Enter on Windows). Reading from stdin keeps the value out of shell history.

### 1. Google: one reader account for Search Console and GA4

The routine has no key for it. It asks Google for short-lived tokens as `seo-reader@<secrets project>`, which needs
the signed-in user to hold Token Creator on it. If the project already has `seo-reader` (gigabiome's does), only the
property grants and the two Analytics APIs are new.

```bash
gcloud services enable searchconsole.googleapis.com iamcredentials.googleapis.com \
  analyticsdata.googleapis.com analyticsadmin.googleapis.com --project=<secrets project>
gcloud iam service-accounts create seo-reader --project=<secrets project> --display-name="SEO routine (read-only)"
gcloud iam service-accounts add-iam-policy-binding seo-reader@<secrets project>.iam.gserviceaccount.com \
  --project=<secrets project> --member=user:<owner email> --role=roles/iam.serviceAccountTokenCreator
```

- **Search Console** → `environmentdashboard.org` (domain property, verified by the apex TXT record) → Settings →
  Users and permissions → Add user `seo-reader@…` with **Full** permission. URL Inspection needs Full; Restricted is
  not enough. Submit `https://environmentdashboard.org/sitemap.xml` under Sitemaps if it is not there.
- **GA4**: create a property "Environment Dashboard" with a web data stream for `https://environmentdashboard.org`.
  Then:
  - Leave Enhanced measurement on, including "Page changes based on browser history events". That is how a
    dashboard view opened inside a chapter (`?v=…`) becomes its own page view.
  - Turn Google signals off (Data collection), and leave ads personalisation off. The privacy page says both are off.
  - Set Data retention to 14 months.
  - Add `seo-reader@…` as a **Viewer** in Property access management.
  - Set the stream's measurement ID as the repo variable the build inlines:
    `gh variable set NEXT_PUBLIC_GA_MEASUREMENT_ID --body G-XXXXXXX`. `check-deploy-env` refuses a production build
    without it.
  The routine finds the property itself: the one the reader can see whose web stream is this host.

A 403 means one of three things:
- "API has not been used": an API was not enabled.
- "Permission 'iam.serviceAccounts.getAccessToken' denied": the Token Creator binding is missing or has not
  propagated yet (allow a few minutes).
- An empty site or property list: the account was not added to the property.

### 2. Bing Webmaster Tools

The site is verified in Bing (a CNAME, see `docs/runbook.md`). The account-wide API key is the secret
`bing-webmaster-api-key`. It may already exist in the secrets project; otherwise copy it from Settings → API access:

```bash
gcloud secrets create bing-webmaster-api-key --project=<secrets project> --replication-policy=automatic --data-file=-
```

### 3. Cloudflare: an analytics read token

The routine only reads, so it has its own token rather than the deploy's. Cloudflare → My Profile → API Tokens →
Create Token → Custom, with **Account · Account Analytics · Read** and **Zone · Analytics · Read** on
`environmentdashboard.org`:

```bash
gcloud secrets create cloudflare-api-token-envdash-analytics --project=<secrets project> --replication-policy=automatic --data-file=-
```

## What the audit checks

The build (`web/scripts/check-build.mjs`) already fails on provenance, licence classes, canonicals, duplicate
titles and copy rules. The audit checks what only exists after a deploy:

| Check | The failure it catches |
|---|---|
| redirects | `http://`, `www.` or the `.com` twin not reaching the https apex with one permanent redirect |
| robots sitemap / AI crawler access | Cloudflare prepending a managed robots.txt (first match wins) that blocks AI crawlers |
| sitemap pages | Any sitemap URL that is not a 200, self-canonical, indexable, uniquely titled, described page with parseable JSON-LD |
| OG images | An og:image served with the wrong content type |
| structured data | Organization + WebSite on home; Dataset on every redistributable data page |
| llms.txt | A chapter missing from what answer engines read |
| deployed build | The live sitemap differing from the local build: built but not deployed, or deployed from elsewhere |
| analytics beacon / GA4 tag | No visitor data, silently (both are inlined at build time) |
| security headers / CSP allows analytics | `_headers` not applied; a CSP that blocks gtag |
| open data | The catalogue not served, or served without CORS |
| 404 / preview noindex | Soft 404s; `environmentdashboard.pages.dev` competing with the real site |
| IndexNow key | Every submission rejected with 403 |
