import type { MetadataRoute } from "next";

import { absoluteUrl } from "@/lib/site-url";

// Static export: metadata routes must be forced static or the build fails.
export const dynamic = "force-static";

// AI crawlers are named explicitly and allowed: being cited accurately in AI answers is part of the point (gigabiome).
const AI_CRAWLERS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot",
  "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot"];

// The `__next.*.txt` files are React Server Component payloads the client fetches to prefetch and navigate between
// pages. Every page's HTML carries its own payload inline, so no crawler needs them to read or render a page
// (check-build fails if any HTML page references one). On 2026-12-03, 16,044 of OAI-SearchBot's 24,840 verified
// fetches in 7 days (65%) were these files, which is crawl spent on nothing a reader or an answer can use.
// A named group replaces the `*` group for that crawler, so every group carries the rule.
const RSC_PAYLOADS = "/*__next.";

export default function robots(): MetadataRoute.Robots {
  return {
    rules: ["*", ...AI_CRAWLERS].map((userAgent) => ({ userAgent, allow: "/", disallow: RSC_PAYLOADS })),
    sitemap: absoluteUrl("/sitemap.xml"),
    host: absoluteUrl("/"),
  };
}
