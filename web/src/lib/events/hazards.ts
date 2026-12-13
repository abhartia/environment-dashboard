import type { FeedEvent, RegionalAssessment } from "@/gen/hey-api/types.gen";

/**
 * Words and colours for the extreme weather feed. Client-safe: labels only, no data. Colour carries the kind of
 * weather (the Atlas rule: colour only where it carries data); the five families share the site's chart palette.
 */
export type Hazard = FeedEvent["hazard"];

export const FAMILIES = [
  { id: "rain", label: "Floods and storms", colour: "var(--chart-1)", hazards: ["flood", "heavy-rain", "storm"] },
  { id: "cyclone", label: "Tropical cyclones", colour: "var(--chart-4)", hazards: ["tropical-cyclone"] },
  { id: "drought", label: "Drought", colour: "var(--chart-5)", hazards: ["drought"] },
  { id: "fire", label: "Fire", colour: "var(--chart-2)", hazards: ["wildfire"] },
  { id: "heat", label: "Heat", colour: "var(--warm)", hazards: ["heat", "marine-heat"] },
] as const satisfies readonly { id: string; label: string; colour: string; hazards: readonly Hazard[] }[];

export type FamilyId = (typeof FAMILIES)[number]["id"];

export function familyOf(h: Hazard): (typeof FAMILIES)[number] {
  const f = FAMILIES.find((x) => (x.hazards as readonly Hazard[]).includes(h));
  if (!f) throw new Error(`no family for hazard ${h}`);
  return f;
}

export const HAZARD_LABEL: Record<Hazard, string> = {
  flood: "Flood",
  "heavy-rain": "Heavy rain",
  storm: "Storms",
  "tropical-cyclone": "Tropical cyclone",
  drought: "Drought",
  wildfire: "Fire",
  heat: "Heatwave",
  "marine-heat": "Marine heatwave",
};

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

function parts(iso: string): { d: number; m: number; y: number } {
  const [y, m, d] = iso.split("-").map(Number);
  return { d, m, y };
}

/** "4 October 2026". */
export function longDate(iso: string): string {
  const { d, m, y } = parts(iso);
  return `${d} ${MONTHS[m - 1]} ${y}`;
}

/** "21–30 September 2026", "28 November – 5 December 2025", "21 December 2025 – 11 December 2026". */
export function dateRange(start: string, end: string): string {
  if (start === end) return longDate(start);
  const a = parts(start);
  const b = parts(end);
  if (a.y === b.y && a.m === b.m) return `${a.d}–${b.d} ${MONTHS[b.m - 1]} ${b.y}`;
  if (a.y === b.y) return `${a.d} ${MONTHS[a.m - 1]} – ${b.d} ${MONTHS[b.m - 1]} ${b.y}`;
  return `${longDate(start)} – ${longDate(end)}`;
}

/** When the event happened, or when its study came out (a study-only item has no dates of its own). */
export function when(e: Pick<FeedEvent, "start" | "end" | "published">): string {
  if (e.start && e.end) return dateRange(e.start, e.end);
  if (e.published) return `Study published ${longDate(e.published)}`;
  throw new Error("an event with neither dates nor a publication date");
}

const EXTREME_WORDS: Record<RegionalAssessment["extreme"], string> = {
  hot: "hot extremes",
  "heavy-rain": "heavy rain",
  drought: "agricultural and ecological drought",
};

/** The IPCC's assessment for a region, in plain words (its own categories, never stronger or weaker). */
export function regionalWords(r: RegionalAssessment): { change: string; confidence: string | null } {
  const what = EXTREME_WORDS[r.extreme];
  const change = {
    increase: `${what[0].toUpperCase()}${what.slice(1)} has increased since the 1950s`,
    decrease: `${what[0].toUpperCase()}${what.slice(1)} has decreased since the 1950s`,
    "low-agreement": `Studies disagree on how ${what} has changed since the 1950s`,
    "limited-data": `There are too few data and studies to say how ${what} has changed since the 1950s`,
  }[r.change];
  const confidence =
    r.change === "increase" || r.change === "decrease"
      ? {
          high: "high confidence that human influence contributed",
          medium: "medium confidence that human influence contributed",
          "low-agreement": "low confidence that human influence contributed, because studies disagree",
          "low-evidence": "low confidence that human influence contributed, because evidence is limited",
        }[r.confidence]
      : null;
  return { change, confidence };
}
