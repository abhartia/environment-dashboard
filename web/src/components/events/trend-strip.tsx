import "server-only";

import Link from "next/link";

import { Thumb } from "@/components/dash/thumb";
import { crossHref } from "@/lib/dash/href";
import { preview } from "@/lib/dash/kit";
import { people } from "@/lib/dash/people-tree";

/**
 * Beside the recent events, how often extremes have come over the decades: one card per measured series in the
 * people chapter, each the shape of that view's chart and the years it covers, opening the view itself (with its
 * traced number and source). Words that say a series is rising live in those views, which check them against the data.
 */
const TRENDS: { node: string; label: string }[] = [
  { node: "marine-heatwaves", label: "Marine heatwave days" },
  { node: "hot-days", label: "Days of 35 °C or more on land" },
  { node: "hottest-day", label: "Hottest day of the year on land" },
  { node: "rain-observed", label: "Days of extreme rain on land" },
  { node: "drought-observed", label: "Land in extreme drought" },
  { node: "billion-dollar", label: "Billion-dollar disasters, United States" },
];

export function TrendStrip() {
  const cards = TRENDS.map((t) => {
    const n = people.node(t.node);
    const p = preview(n.chart);
    if (p.kind !== "lines") throw new Error(`events trend strip: people/${t.node} is not a series over time`);
    const years = p.series.flatMap((s) => s.points.filter((q) => q[1] !== null).map((q) => q[0]));
    const href = crossHref(`people:${t.node}`);
    if (!href || !years.length) throw new Error(`events trend strip: people/${t.node} has no years or no link`);
    return { ...t, preview: p, href, from: Math.floor(Math.min(...years)), to: Math.floor(Math.max(...years)) };
  });
  return (
    <section aria-labelledby="trends-title" className="flex min-w-0 flex-col gap-1.5 lg:col-start-2 lg:row-start-1">
      <h2 id="trends-title" className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        Over the decades
      </h2>
      <ul className="grid grid-cols-2 gap-2 sm:grid-cols-3 xl:grid-cols-6">
        {cards.map((c, i) => (
          <li key={c.node}>
            <Link href={c.href} className="group flex h-full flex-col gap-1 rounded-lg bg-card p-2 ring-1 ring-border transition-colors hover:ring-foreground">
              <span className="line-clamp-2 text-xs leading-tight font-semibold">{c.label}</span>
              <span className="h-8">
                <Thumb preview={c.preview} delay={0.1 + i * 0.05} />
              </span>
              <span className="text-[11px] text-muted-foreground">
                {c.from}–{c.to}
              </span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
