import type { Metadata } from "next";

import { EventPanel } from "@/components/events/event-panel";
import { EventsBoard, type BoardEvent } from "@/components/events/events-board";
import { TrendStrip } from "@/components/events/trend-strip";
import { QueryProvider } from "@/components/query-provider";
import { Container } from "@/components/site/container";
import { eventFeed, eventFeedPrivate } from "@/lib/data";
import { entityName } from "@/lib/dash/entities";
import { HAZARD_LABEL, longDate, when } from "@/lib/events/hazards";

export const metadata: Metadata = {
  title: "Extreme weather and climate change",
  description:
    "Floods, storms, droughts, fires and heatwaves since December 2025, with the news about each and what the science says about the part climate change played.",
  alternates: { canonical: "/events" },
};

/**
 * The extreme weather feed: every GDACS orange and red alert for floods, tropical cyclones, droughts and fires, and
 * every event World Weather Attribution studied, newest first, on one screen. The list and map are a client island
 * fed only public fields; each event's panel (with the display-only study titles and IPCC statements) is rendered here,
 * on the server, and shown or hidden by the island.
 */
export default function EventsPage() {
  const feed = eventFeed();
  const priv = eventFeedPrivate();
  const studies = new Map(priv.studies.map((s) => [s.post, s]));
  const statements = new Map(priv.statements.map((s) => [s.hazard, s]));

  const board: BoardEvent[] = feed.events.map((e) => ({
    id: e.id,
    hazard: e.hazard,
    kindLabel: HAZARD_LABEL[e.hazard],
    title: e.title,
    when: when(e),
    where: e.place ?? (e.countries.length > 3 ? `${e.countries.slice(0, 3).map(entityName).join(", ")} and others` : e.countries.map(entityName).join(", ")),
    alert: e.alert,
    studied: e.study_ids.length > 0,
    point: e.point ? [e.point[0], e.point[1]] : null,
    countries: e.countries,
  }));

  const intro = `Floods, storms, droughts, fires and heatwaves since ${longDate(feed.since)}, and what the science says about the part climate change played in each.`;

  return (
    <Container className="h-full max-w-7xl overflow-y-auto py-4 lg:overflow-hidden">
      <div className="grid grid-cols-[minmax(0,1fr)] gap-4 lg:h-full lg:grid-cols-[minmax(300px,380px)_minmax(0,1fr)] lg:grid-rows-[auto_minmax(180px,34%)_1fr]">
        <QueryProvider>
          <EventsBoard events={board} heading="Extreme weather" intro={intro} />
        </QueryProvider>
        <TrendStrip />
        <div className="min-h-0 lg:col-start-2 lg:row-start-3 lg:overflow-y-auto lg:overscroll-contain lg:pr-2">
          {feed.events.map((e, i) => {
            const st = statements.get(e.hazard);
            if (!st) throw new Error(`no IPCC statement for ${e.hazard}`);
            return (
              <EventPanel
                key={e.id}
                event={e}
                studies={e.study_ids.map((p) => {
                  const s = studies.get(p);
                  if (!s) throw new Error(`no study ${p} in the private feed`);
                  return s;
                })}
                statement={st}
                hidden={i !== 0}
              />
            );
          })}
        </div>
      </div>
    </Container>
  );
}
