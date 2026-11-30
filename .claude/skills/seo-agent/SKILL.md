---
name: seo-agent
description: Run the environmentdashboard.org SEO and AI-discovery routine. It pulls Search Console, URL Inspection, GA4, Bing, the crawl log and visitor signals, checks the live site, changes the site to suit the data (never articles), and writes the worklog. Use when asked to run SEO, do the SEO run, improve search or AI visibility, or act on search data.
---

# SEO run

The runbook is **[tools/seo/PLAYBOOK.md](../../../tools/seo/PLAYBOOK.md)**. Read it and follow it end to end. This
file exists so the routine is invocable and so it cannot start in the wrong place.

1. **Read `tools/seo/worklog/WORKLOG.md` first** (the Open bets table and the last few entries) and
   `tools/seo/worklog/PATTERNS.md`. You have no memory of the last run.
2. **Get the data before choosing the work:** `uv run --project tools/seo tools/seo/fetch_signals.py --compare 7`.
   Exit 1 means a blind run: say so, and do not invent work. A missing source is never a zero.
3. **Health check:** `uv run --project tools/seo tools/seo/seo_audit.py`. Fix FAILs first.
4. **Respect the lag.** Never judge, revert or compete with a change before its review date.
5. **Ship verified:** web typecheck, lint, tests and `npm run build` must all pass. Push to `main`, wait for the
   deploy, and check that the audit's `deployed build` passes.
6. **End with `uv run --project tools/seo tools/seo/growth.py`** and lead the write-up with it.

The objective is more people arriving with a question about the climate, from search and AI answers, and leaving
understanding the answer. **No articles, ever.** The levers are:
- making the views that exist findable;
- data-derived page types behind a content floor;
- structure and machine-readable discovery.

Every number comes from `data/`, and `AGENTS.md`'s rules bind every change.
