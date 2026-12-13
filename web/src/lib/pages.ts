/**
 * Every indexable static page with the date its content last really changed. The sitemap and llms.txt read this;
 * data-driven pages (/data, /sources) add their own entries dated by data vintage.
 * Never bump a date without a real change: a lastmod that moves on every deploy teaches crawlers to ignore it.
 */
import { CHAPTER_META } from "@/lib/dash/meta";

export type StaticPage = { path: string; title: string; summary: string; updated: string; priority: number };

const SITE_START = "2026-10-04";

export const STATIC_PAGES: StaticPage[] = [
  { path: "/", title: "Home", summary: "The climate from 1850 to today in seven measurements, each opening its chapter, and what the climate models project for every country, state and province.", updated: "2026-10-16", priority: 1 },
  ...CHAPTER_META.map((c) => ({ path: `/${c.slug}`, title: c.title, summary: c.question, updated: "2026-10-05", priority: 0.9 })),
  { path: "/events", title: "Extreme weather", summary: "Floods, storms, droughts, fires and heatwaves since December 2025, with the news about each and what the science says about the part climate change played.", updated: "2026-12-13", priority: 0.9 },
  { path: "/data", title: "Data", summary: "Every published number with its producer, version, licence and provenance.", updated: SITE_START, priority: 0.8 },
  { path: "/sources", title: "Sources", summary: "Every data source, its licence quoted from its own terms, and its status.", updated: SITE_START, priority: 0.7 },
  { path: "/status", title: "Status", summary: "How each source fared in the latest weekly check.", updated: SITE_START, priority: 0.3 },
  { path: "/methods", title: "Methods", summary: "How every number is sourced, fetched, archived, transformed, checked and licensed.", updated: SITE_START, priority: 0.7 },
  { path: "/about", title: "About", summary: "Why the site exists and how it is kept honest.", updated: SITE_START, priority: 0.5 },
  { path: "/corrections", title: "Corrections", summary: "Our mistakes and method changes, with dates and before-and-after values.", updated: SITE_START, priority: 0.4 },
  { path: "/privacy", title: "Privacy", summary: "Page counts, and Google Analytics only with your agreement where the law asks for it.", updated: "2026-11-29", priority: 0.2 },
  { path: "/accessibility", title: "Accessibility", summary: "WCAG 2.2 AA target and known gaps.", updated: SITE_START, priority: 0.2 },
];
