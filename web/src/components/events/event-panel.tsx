import "server-only";

import Link from "next/link";

import { Badge } from "@/components/ui/badge";
import type { FeedEvent, FeedStatement, FeedStudy } from "@/gen/hey-api/types.gen";
import { entityName } from "@/lib/dash/entities";
import { HAZARD_LABEL, familyOf, longDate, regionalWords, when } from "@/lib/events/hazards";
import { sourcePath } from "@/lib/routes";
import { cn } from "@/lib/utils";

/** A quote with its footnote markers (written ^n in the pipeline) as superscripts. */
function Quote({ text }: { text: string }) {
  const parts = text.split(/\^(\d+)/);
  return (
    <>
      {parts.map((p, i) => (i % 2 ? <sup key={i}>{p}</sup> : p))}
    </>
  );
}

function newsDate(published: string): string {
  return longDate(published.slice(0, 10));
}

/**
 * One event in full, rendered on the server only: it is the one place the display-only parts (World Weather
 * Attribution's study titles, the IPCC's statements) are shown, as text and links in the page, never as data.
 */
export function EventPanel({
  event: e,
  studies,
  statement,
  hidden,
}: {
  event: FeedEvent;
  studies: FeedStudy[];
  statement: FeedStatement;
  hidden: boolean;
}) {
  const fam = familyOf(e.hazard);
  const places = e.countries.map(entityName);
  // GDACS names a drought by every country it touches; such a title already says where, so it is set smaller and the
  // line under it gives only the dates.
  const listTitle = e.title.length > 70;
  return (
    <article data-event-panel={e.id} hidden={hidden} aria-labelledby={`t-${e.id}`} className="flex scroll-mt-20 flex-col gap-4">
      <header className="flex flex-col gap-1">
        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold uppercase tracking-wide" style={{ color: fam.colour }}>
          <span aria-hidden="true" className="size-2.5 rounded-full" style={{ background: fam.colour }} />
          {HAZARD_LABEL[e.hazard]}
          {e.alert ? (
            <Badge variant="outline" className="text-[10px] uppercase">
              GDACS {e.alert.toLowerCase()} alert
            </Badge>
          ) : null}
        </div>
        <h2 id={`t-${e.id}`} className={cn("leading-tight font-black tracking-tight text-balance", listTitle ? "text-lg" : "text-2xl")}>
          {e.title}
        </h2>
        <p className="text-sm text-muted-foreground">
          {when(e)}
          {listTitle ? "" : e.place ? ` · ${e.place}` : places.length ? ` · ${places.join(", ")}` : ""}
        </p>
      </header>

      <section aria-label="What the science says" className="flex flex-col gap-3">
        <h3 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">What the science says</h3>
        {studies.length ? (
          studies.map((s) => (
            <div key={s.post} className="rounded-xl bg-foreground p-4 text-background">
              <p className="text-xs font-semibold tracking-wide uppercase opacity-70">Studied by World Weather Attribution, {longDate(s.published)}</p>
              <a href={s.url} className="mt-1 block text-lg leading-snug font-bold underline decoration-1 underline-offset-4 hover:decoration-2" rel="noopener">
                <cite className="not-italic">{s.title}</cite>
              </a>
            </div>
          ))
        ) : (
          <p className="text-sm">
            World Weather Attribution has not studied this event. What is known is what the IPCC found for this kind of extreme:
          </p>
        )}
        {e.regional ? (
          <RegionalNote event={e} />
        ) : null}
        <figure className="border-l-2 pl-3" style={{ borderColor: fam.colour }}>
          <blockquote className="text-sm leading-relaxed">
            <Quote text={statement.quote} />
          </blockquote>
          <figcaption className="mt-1 text-xs text-muted-foreground">
            IPCC Sixth Assessment Report, Working Group I, Summary for Policymakers, statement {statement.paragraph} (2021).{" "}
            <Link href={sourcePath("ipcc-ar6-wg1-spm")} className="underline">
              Source
            </Link>
          </figcaption>
        </figure>
      </section>

      {e.kind === "gdacs" ? (
        <section aria-label="In the news" className="flex flex-col gap-2">
          <h3 className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">In the news</h3>
          {e.news.length ? (
            <ul className="flex flex-col gap-2">
              {e.news.map((n) => (
                <li key={n.url} className="text-sm leading-snug">
                  <a href={n.url} rel="noopener nofollow" className="font-medium underline decoration-border underline-offset-2 hover:decoration-foreground">
                    <cite className="not-italic">{n.title}</cite>
                  </a>
                  <span className="block text-xs text-muted-foreground">
                    {n.outlet} · {newsDate(n.published)}
                  </span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="text-sm text-muted-foreground">No news was matched to this event.</p>
          )}
          <p className="text-xs text-muted-foreground">
            The most recent of <span data-source="gdacs">{e.news_total.toLocaleString("en-GB")}</span> articles the European Commission&apos;s Europe Media Monitor
            matched to this event; headlines belong to their outlets.{" "}
            {e.report_url ? (
              <a href={e.report_url} rel="noopener" className="underline">
                GDACS report
              </a>
            ) : null}
          </p>
        </section>
      ) : (
        <p className="text-xs text-muted-foreground">
          {e.hazard === "heat" || e.hazard === "marine-heat" ? "GDACS does not cover heatwaves" : "No GDACS orange or red alert is matched to this event"}; it is here because World Weather
          Attribution studied it.
        </p>
      )}

      <p className="text-xs text-muted-foreground">
        {e.kind === "gdacs" ? (
          <>
            Alert, dates, places and news:{" "}
            <Link href={sourcePath("gdacs")} className="underline">
              GDACS
            </Link>{" "}
            (CC BY 4.0). A GDACS alert estimates the potential need for international help, from the hazard and the people
            exposed; it does not measure the weather itself.{" "}
          </>
        ) : null}
        {studies.length ? (
          <>
            Study:{" "}
            <Link href={sourcePath("world-weather-attribution")} className="underline">
              World Weather Attribution
            </Link>
            .{" "}
          </>
        ) : null}
        {e.regional ? (
          <>
            Regional assessment:{" "}
            <Link href={sourcePath("ipcc-ar6-wg1-spm3")} className="underline">
              IPCC AR6 Figure SPM.3 data
            </Link>{" "}
            and{" "}
            <Link href={sourcePath("iturbide-2020-ar6-regions")} className="underline">
              AR6 reference regions
            </Link>{" "}
            (CC BY 4.0).
          </>
        ) : null}
      </p>
    </article>
  );
}

function RegionalNote({ event: e }: { event: FeedEvent }) {
  const r = e.regional!;
  const w = regionalWords(r);
  return (
    <div className="rounded-xl bg-card p-3 text-sm">
      <p className="text-xs font-semibold tracking-wide text-muted-foreground uppercase">
        IPCC, for the region {r.region_name} ({r.region}) as a whole
      </p>
      <p className="mt-1">
        {w.change}
        {w.confidence ? `, with ${w.confidence}` : ""}.
      </p>
      <p className="mt-1 text-xs text-muted-foreground">
        The region GDACS places this {HAZARD_LABEL[e.hazard].toLowerCase()} in. An assessment of the region since the 1950s, not of this event.
      </p>
    </div>
  );
}
