import "server-only";

import { readFileSync } from "node:fs";
import path from "node:path";

import type {
  Catalog,
  CatalogEntry,
  EventFeed,
  EventFeedPrivate,
  GeoIndex,
  Indicator,
  IndicatorFile,
  Observation,
  Source,
  SourceList,
  Status,
} from "@/gen/hey-api/types.gen";
import { expandIndicator } from "@/lib/indicator-table";

/**
 * The one data door (pattern from gigabiome's lib/demo/data.ts). Pages read published numbers only through these
 * functions, at build time, from web/.generated (copied there by scripts/sync-data.mjs from data/ and
 * data-private/). Unknown ids throw, so a typo fails the build instead of rendering nothing.
 */

const ROOT = path.join(process.cwd(), ".generated", "v1");

function readJson<T>(rel: string): T {
  return JSON.parse(readFileSync(path.join(ROOT, rel), "utf8")) as T;
}

// Memoised for a build (one read per file); re-read on every request in development, where `npm run build`'s
// sync-data can replace .generated/ while the dev server keeps running.
const MEMO = process.env.NODE_ENV === "production";

let catalogCache: Catalog | null = null;
let sourcesCache: Map<string, Source> | null = null;
const indicatorCache = new Map<string, Indicator>();

export function catalog(): Catalog {
  if (!MEMO) return readJson<Catalog>("catalog.json");
  catalogCache ??= readJson<Catalog>("catalog.json");
  return catalogCache;
}

export function catalogEntry(id: string): CatalogEntry {
  const entry = catalog().indicators.find((e) => e.id === id);
  if (!entry) throw new Error(`Unknown indicator "${id}": it is not in data/v1/catalog.json`);
  return entry;
}

/**
 * The full indicator, public or private, with its observations as records (the file stores them as columns; see
 * lib/indicator-table.ts). Private values may only be rendered on the server, never passed to a client component.
 */
export function indicator(id: string): Indicator {
  const cached = MEMO ? indicatorCache.get(id) : undefined;
  if (cached) return cached;
  catalogEntry(id);
  const ind = expandIndicator(readJson<IndicatorFile>(`indicators/${id}.json`));
  indicatorCache.set(id, ind);
  return ind;
}

export function sources(): Source[] {
  if (!MEMO) sourcesCache = null;
  sourcesCache ??= new Map(readJson<SourceList>("sources.json").sources.map((s) => [s.id, s]));
  return [...sourcesCache.values()];
}

export function source(id: string): Source {
  sources();
  const s = sourcesCache!.get(id);
  if (!s) throw new Error(`Unknown source "${id}": it is not in data/v1/sources.json`);
  return s;
}

/** The extreme weather feed (public: GDACS alerts, matched news, the IPCC's regional assessments). */
export function eventFeed(): EventFeed {
  return readJson<EventFeed>("events/feed.json");
}

/**
 * The feed's display-only parts: World Weather Attribution's study titles and links, and the IPCC's statements. Render
 * them on the server only; never pass them to a client component.
 */
export function eventFeedPrivate(): EventFeedPrivate {
  return readJson<EventFeedPrivate>("events/studies.json");
}

export function status(): Status {
  return readJson<Status>("status.json");
}

/** The map shapes' index (data/v1/geo/index.json): each file, its origins, licence and credit. */
export function geoIndex(): GeoIndex {
  return readJson<GeoIndex>("geo/index.json");
}

/** The map files built from a source (its shapes are published, though it publishes no numbers). */
export function geoFilesOfSource(sourceId: string): GeoIndex["files"] {
  const g = geoIndex();
  return g.origins.some((o) => o.source_id === sourceId) ? g.files : [];
}

/** Indicators that read from a source. */
export function indicatorsOfSource(sourceId: string): CatalogEntry[] {
  return catalog().indicators.filter((e) => e.source_ids.includes(sourceId));
}

export type Pick = { entity?: string; period?: string; dims?: Record<string, string> };

/** One observation: the latest headline by default, or the one matching entity/period/dims exactly. */
export function observation(id: string, pick: Pick = {}): Observation {
  const ind = indicator(id);
  const entity = pick.entity ?? ind.headline_entity;
  const period = pick.period ?? ind.latest.period;
  const dims = pick.dims ?? (pick.period || pick.entity ? undefined : ind.latest.dims);
  const matches = ind.observations.filter(
    (o) =>
      o.entity === entity &&
      o.period === period &&
      (dims === undefined || Object.entries(dims).every(([k, v]) => o.dims[k] === v)) &&
      (dims === undefined || Object.keys(o.dims).length === Object.keys(dims).length),
  );
  if (matches.length !== 1) {
    throw new Error(
      `${id}: ${matches.length} observations match entity=${entity} period=${period} dims=${JSON.stringify(dims ?? {})}; expected exactly 1`,
    );
  }
  const obs = matches[0];
  if (obs.value === null) throw new Error(`${id} ${entity} ${period}: no value (${obs.missing_reason})`);
  return obs;
}
