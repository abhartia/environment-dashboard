"use client";

import { useQuery } from "@tanstack/react-query";
import { geoEqualEarth, geoPath } from "d3-geo";
import { motion, useReducedMotion } from "motion/react";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { feature } from "topojson-client";
import type { GeometryCollection, Topology } from "topojson-specification";

import { useSize } from "@/components/dash/use-size";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { getWorldShapesOptions } from "@/gen/hey-api/@tanstack/react-query.gen";
import { FAMILIES, familyOf, type FamilyId, type Hazard } from "@/lib/events/hazards";
import { cn } from "@/lib/utils";

/** One feed item as the board needs it: public fields only (the display-only study titles stay in the server panels). */
export type BoardEvent = {
  id: string;
  hazard: Hazard;
  kindLabel: string;
  title: string;
  when: string;
  where: string;
  alert: "Orange" | "Red" | null;
  studied: boolean;
  point: [number, number] | null;
  countries: string[];
};

const PARAM = "e";

function fromUrl(ids: Set<string>): string | null {
  const v = new URLSearchParams(window.location.search).get(PARAM);
  return v && ids.has(v) ? v : null;
}

/**
 * The feed: a list of events, newest first, beside a world map where each alert is a dot in its kind's colour and a
 * studied event's countries are shaded. Choosing an event in either opens its panel (rendered on the server, beside
 * this component, and shown by toggling `hidden`, so no study text passes through here). The open event is in the URL
 * (?e=), so the back button walks back through what was opened and any event can be shared.
 */
export function EventsBoard({ events, heading, intro }: { events: BoardEvent[]; heading: string; intro: string }) {
  const ids = useMemo(() => new Set(events.map((e) => e.id)), [events]);
  const first = events[0]?.id ?? "";
  const [selected, setSelected] = useState<string>(first);
  const [families, setFamilies] = useState<FamilyId[]>(FAMILIES.map((f) => f.id));
  const listRef = useRef<HTMLOListElement | null>(null);
  const reveal = useRef(false);

  // The URL decides on arrival and on back/forward.
  useEffect(() => {
    const sync = () => setSelected(fromUrl(ids) ?? first);
    sync();
    window.addEventListener("popstate", sync);
    return () => window.removeEventListener("popstate", sync);
  }, [ids, first]);

  // Show the open event's server-rendered panel, hide the rest.
  useEffect(() => {
    for (const el of document.querySelectorAll<HTMLElement>("[data-event-panel]")) {
      el.hidden = el.dataset.eventPanel !== selected;
    }
    // On one column the panel sits below the list and map, so a choice made there brings it into view; on two
    // columns the list keeps the chosen row in sight instead.
    if (reveal.current && !window.matchMedia("(min-width: 1024px)").matches) {
      document.querySelector(`[data-event-panel="${CSS.escape(selected)}"]`)?.scrollIntoView({ block: "start", behavior: "smooth" });
    } else {
      const list = listRef.current;
      const item = list?.querySelector<HTMLElement>(`[data-event="${CSS.escape(selected)}"]`);
      if (list && item) {
        const top = item.offsetTop - list.offsetTop;
        if (top < list.scrollTop || top + item.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = top - list.clientHeight / 3;
      }
    }
    reveal.current = false;
  }, [selected]);

  const choose = useCallback((id: string) => {
    reveal.current = true;
    setSelected(id);
    const url = new URL(window.location.href);
    url.searchParams.set(PARAM, id);
    window.history.pushState(null, "", url);
  }, []);

  const shown = events.filter((e) => (families as string[]).includes(familyOf(e.hazard).id));

  return (
    <>
      <div className="flex min-h-0 flex-col gap-3 lg:row-span-3">
        <div className="flex flex-col gap-1">
          <h1 className="text-3xl leading-none font-black tracking-tight">{heading}</h1>
          <p className="text-sm text-muted-foreground">{intro}</p>
        </div>
        <ToggleGroup
          type="multiple"
          value={families}
          onValueChange={(v) => setFamilies((v.length ? v : FAMILIES.map((f) => f.id)) as FamilyId[])}
          className="flex flex-wrap justify-start gap-1"
          aria-label="Kinds of weather shown"
        >
          {FAMILIES.map((f) => (
            <ToggleGroupItem key={f.id} value={f.id} size="sm" className="h-7 gap-1.5 rounded-full px-2.5 text-xs data-[state=off]:opacity-45">
              <span aria-hidden="true" className="size-2.5 rounded-full" style={{ background: f.colour }} />
              {f.label}
            </ToggleGroupItem>
          ))}
        </ToggleGroup>
        <ol ref={listRef} aria-label="Events, newest first" className="-mx-2 max-h-[45svh] min-h-0 flex-1 overflow-y-auto overscroll-contain px-2 pb-2 lg:max-h-none">
          {shown.map((e) => {
            const fam = familyOf(e.hazard);
            const on = e.id === selected;
            return (
              <li key={e.id} data-event={e.id}>
                <button
                  type="button"
                  onClick={() => choose(e.id)}
                  aria-current={on ? "true" : undefined}
                  className={cn(
                    "group flex w-full items-start gap-3 rounded-lg px-2 py-2 text-left transition-colors",
                    on ? "bg-card ring-1 ring-border" : "hover:bg-card",
                  )}
                >
                  <span aria-hidden="true" className="mt-1.5 size-2.5 shrink-0 rounded-full" style={{ background: fam.colour }} />
                  <span className="min-w-0 flex-1">
                    <span className="block truncate text-sm font-semibold">{e.title}</span>
                    <span className="block truncate text-xs text-muted-foreground">
                      {e.when}
                      {e.where ? ` · ${e.where}` : ""}
                    </span>
                  </span>
                  {e.studied ? (
                    <span className="mt-0.5 shrink-0 rounded-full border border-foreground px-1.5 text-[10px] font-semibold leading-4 uppercase" title="Studied by World Weather Attribution">
                      Studied
                    </span>
                  ) : null}
                </button>
              </li>
            );
          })}
        </ol>
      </div>
      <EventsMap events={shown} selected={selected} onSelect={choose} />
    </>
  );
}

type Countries = GeometryCollection<{ rp?: [number, number] }>;

/** Longitudes further than this from the map's centre sit at its left or right edge, where the Pacific is cut. */
const EDGE = 150;
/** A country whose outline covers less than this many square pixels is too small to see at world scale. */
const TINY = 6;

/** The shortest signed turn from longitude a to b, in degrees (-180 to 180). */
const turn = (a: number, b: number) => ((((b - a) % 360) + 540) % 360) - 180;

/**
 * Where the map centres for an open event: on Greenwich while every place it marks is clear of the edges; otherwise on
 * the event itself (the mean direction of its longitudes), so places either side of the 180° line, such as Fiji and
 * Samoa, sit together instead of at opposite edges.
 */
function centreFor(lons: number[]): number {
  if (!lons.length || lons.every((l) => Math.abs(l) <= EDGE)) return 0;
  const rad = Math.PI / 180;
  const x = lons.reduce((a, l) => a + Math.cos(l * rad), 0);
  const y = lons.reduce((a, l) => a + Math.sin(l * rad), 0);
  return Math.atan2(y, x) / rad;
}

function EventsMap({ events, selected, onSelect }: { events: BoardEvent[]; selected: string; onSelect: (id: string) => void }) {
  const reduce = useReducedMotion();
  const { ref, size } = useSize<HTMLDivElement>({ w: 240, h: 140 });
  const world = useQuery({ ...getWorldShapesOptions(), staleTime: Number.POSITIVE_INFINITY });
  const open = events.find((e) => e.id === selected) ?? null;

  // The shapes and the fit, once per size: fitted on Greenwich. Turning an Equal Earth map about the pole keeps its
  // outline, so the same scale and offset hold at any centre.
  const geo = useMemo(() => {
    if (!world.data || !size) return null;
    const topo = world.data as unknown as Topology<{ countries: Countries }>;
    const fc = feature(topo, topo.objects.countries);
    const land = { ...fc, features: fc.features.filter((f) => f.id !== "ATA") };
    const fit = geoEqualEarth().fitExtent(
      [
        [4, 4],
        [Math.max(8, size.w - 4), Math.max(8, size.h - 4)],
      ],
      land,
    );
    // Each country's representative point (a point inside it), where a study with no coordinates of its own is
    // marked: a ring, not a dot, because it says "somewhere in this country", not where.
    const rp = new Map(fc.features.flatMap((f) => (f.properties?.rp ? [[String(f.id), f.properties.rp] as const] : [])));
    return { land, rp, scale: fit.scale(), translate: fit.translate() };
  }, [world.data, size]);

  const lons = open ? (open.point ? [open.point[0]] : open.countries.flatMap((c) => (geo?.rp.get(c) ? [geo.rp.get(c)![0]] : []))) : [];
  const target = centreFor(lons);
  const [centre, setCentre] = useState(target);
  const centreRef = useRef(centre);
  useEffect(() => {
    const from = centreRef.current;
    const by = turn(from, target);
    if (Math.abs(by) < 0.01) return;
    const start = performance.now();
    const ms = reduce ? 0 : 700;
    let frame = 0;
    const step = (now: number) => {
      const t = ms ? Math.min(1, (now - start) / ms) : 1;
      const eased = 1 - Math.pow(1 - t, 3);
      centreRef.current = from + by * eased;
      setCentre(centreRef.current);
      if (t < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [target, reduce]);

  const drawn = useMemo(() => {
    if (!geo) return null;
    const projection = geoEqualEarth().scale(geo.scale).translate(geo.translate).rotate([-centre, 0]);
    const path = geoPath(projection);
    return {
      projection,
      shapes: geo.land.features.map((f) => ({ id: String(f.id), d: path(f) ?? "", tiny: path.area(f) < TINY })),
      inside: new Map([...geo.rp].flatMap(([id, p]) => {
        const xy = projection(p);
        return xy ? [[id, xy] as const] : [];
      })),
    };
  }, [geo, centre]);

  const shaded = new Set(open && !open.point ? open.countries : []);
  const drawnIds = new Map((drawn?.shapes ?? []).map((sh) => [sh.id, sh.tiny] as const));
  const tinyOrMissing = new Set([...shaded].filter((c) => drawnIds.get(c) ?? true));
  const highlighted = new Set(open ? open.countries : []);
  const colour = open ? familyOf(open.hazard).colour : "transparent";

  return (
    <div ref={ref} className="relative min-h-[180px] overflow-hidden rounded-xl bg-paper lg:col-start-2 lg:row-start-2">
      {drawn && size ? (
        <svg width={size.w} height={size.h} className="absolute inset-0" role="img" aria-label="World map of the events in the list: a dot where each GDACS alert is centred, a ring in each country of a study with no alert, and the countries of an open study shaded (inside the ring for an island too small to draw). The map turns to centre an open event that would sit at its edge.">
          <g>
            {drawn.shapes.map((s) => (
              <path
                key={s.id}
                d={s.d}
                fill={shaded.has(s.id) ? colour : highlighted.has(s.id) ? "var(--border)" : "#ffffff"}
                fillOpacity={shaded.has(s.id) ? 0.55 : 1}
                stroke="var(--border)"
                strokeWidth={0.5}
              />
            ))}
          </g>
          <g>
            {events
              .filter((e) => e.point && e.id !== selected)
              .map((e) => {
                const xy = drawn.projection(e.point!);
                if (!xy) return null;
                return (
                  <circle
                    key={e.id}
                    cx={xy[0]}
                    cy={xy[1]}
                    r={4}
                    fill={familyOf(e.hazard).colour}
                    fillOpacity={0.7}
                    stroke="#ffffff"
                    strokeWidth={1}
                    className="cursor-pointer"
                    onClick={() => onSelect(e.id)}
                  >
                    <title>{e.title}</title>
                  </circle>
                );
              })}
            {events
              .filter((e) => !e.point)
              .flatMap((e) =>
                e.countries.flatMap((c) => {
                  const xy = drawn.inside.get(c);
                  if (!xy) return [];
                  const on = e.id === selected;
                  // An island too small to draw (or with no outline at this scale) is shaded inside its ring instead,
                  // so the ring visibly sits on land.
                  const unseen = on && tinyOrMissing.has(c);
                  return [
                    <g key={`${e.id}-${c}`} className="cursor-pointer" onClick={() => onSelect(e.id)}>
                      <title>{`${e.title} (studied; marked at the country, not the place)`}</title>
                      <circle cx={xy[0]} cy={xy[1]} r={on ? 6 : 4} fill="#ffffff" stroke={familyOf(e.hazard).colour} strokeWidth={on ? 3 : 1.75} />
                      {unseen ? <circle cx={xy[0]} cy={xy[1]} r={3} fill={colour} fillOpacity={0.55} /> : null}
                    </g>,
                  ];
                }),
              )}
            {open?.point
              ? (() => {
                  const xy = drawn.projection(open.point);
                  if (!xy) return null;
                  return (
                    <g key={open.id} transform={`translate(${xy[0]},${xy[1]})`}>
                      <motion.circle
                        r={14}
                        fill="none"
                        stroke={colour}
                        strokeWidth={2}
                        initial={reduce ? false : { r: 30, opacity: 0 }}
                        animate={{ r: 14, opacity: 1 }}
                        transition={{ duration: 0.45, ease: "easeOut" }}
                      />
                      <circle r={6} fill={colour} stroke="#ffffff" strokeWidth={1.5} />
                    </g>
                  );
                })()
              : null}
          </g>
        </svg>
      ) : (
        <div className="flex h-full items-center justify-center text-xs text-muted-foreground">{world.isError ? "The map could not load." : ""}</div>
      )}
    </div>
  );
}
