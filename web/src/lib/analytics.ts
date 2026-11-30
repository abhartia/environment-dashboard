/**
 * Google Analytics 4: who is counted, and on what terms (pattern from wadecv).
 *
 * - Consent Mode starts every page at "denied". gtag sets no cookie until the visitor's choice is "granted".
 * - Visitors whose browser clock is set to an EEA, UK or Swiss time zone start "pending" and see the banner. Everyone
 *   else starts "granted". A static site has no server to read the visitor's country, so the time zone is the signal
 *   the browser offers. Global Privacy Control, or an earlier "no", always means denied.
 * - Only the production host is ever counted. Previews, localhost and test runs load nothing.
 * - Operators and agents exclude their own browser once with `?envdash_analytics=off` (`=on` undoes it). At a few
 *   visits a day, one verification pass would otherwise be most of the sample (wadecv's 2026-09-02 lesson).
 *
 * The measurement ID is inlined at build time. An empty value means this build counts nothing, and
 * check-deploy-env refuses a production build without a real one.
 */
import { useSyncExternalStore } from "react";

export const GA_MEASUREMENT_ID = process.env.NEXT_PUBLIC_GA_MEASUREMENT_ID ?? "";
export const PRODUCTION_HOST = "environmentdashboard.org";

export type Consent = "granted" | "denied" | "pending";

const CONSENT_KEY = "envdash_analytics_consent";
const OPT_OUT_KEY = "envdash_analytics_opt_out";
export const OPT_OUT_PARAM = "envdash_analytics";

// IANA zones in the EEA, the UK and Switzerland (wadecv's list).
const CONSENT_ZONES = new Set([
  "Europe/Amsterdam", "Europe/Andorra", "Europe/Athens", "Europe/Belfast", "Europe/Belgrade", "Europe/Berlin",
  "Europe/Bratislava", "Europe/Brussels", "Europe/Bucharest", "Europe/Budapest", "Europe/Busingen",
  "Europe/Copenhagen", "Europe/Dublin", "Europe/Gibraltar", "Europe/Guernsey", "Europe/Helsinki",
  "Europe/Isle_of_Man", "Europe/Istanbul", "Europe/Jersey", "Europe/Lisbon", "Europe/Ljubljana", "Europe/London",
  "Europe/Luxembourg", "Europe/Madrid", "Europe/Malta", "Europe/Mariehamn", "Europe/Monaco", "Europe/Oslo",
  "Europe/Paris", "Europe/Podgorica", "Europe/Prague", "Europe/Riga", "Europe/Rome", "Europe/San_Marino",
  "Europe/Sarajevo", "Europe/Skopje", "Europe/Sofia", "Europe/Stockholm", "Europe/Tallinn", "Europe/Tirane",
  "Europe/Vaduz", "Europe/Vatican", "Europe/Vienna", "Europe/Vilnius", "Europe/Warsaw", "Europe/Zagreb",
  "Europe/Zurich", "Atlantic/Azores", "Atlantic/Canary", "Atlantic/Faroe", "Atlantic/Madeira", "Atlantic/Reykjavik",
]);

export function needsConsentPrompt(timeZone: string): boolean {
  return CONSENT_ZONES.has(timeZone);
}

/** `?envdash_analytics=off` -> true, `=on` -> false, absent or unrecognised -> null (a typo must not mean "off"). */
export function parseOptOutParam(search: string): boolean | null {
  const raw = new URLSearchParams(search).get(OPT_OUT_PARAM);
  return raw === "off" ? true : raw === "on" ? false : null;
}

type Snapshot = { consent: Consent; optedOut: boolean; counted: boolean };
const SERVER: Snapshot = { consent: "denied", optedOut: false, counted: false };

let state: Snapshot | null = null;
const listeners = new Set<() => void>();

function read(key: string): string | null {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null; // storage blocked: nothing was stored
  }
}

function write(key: string, value: string) {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // storage blocked: the choice holds for this page only
  }
}

function initial(): Snapshot {
  const param = parseOptOutParam(window.location.search);
  if (param !== null) write(OPT_OUT_KEY, param ? "true" : "false");
  const optedOut = read(OPT_OUT_KEY) === "true";
  if (param !== null) console.info(`envdash analytics: this browser is ${optedOut ? "excluded" : "counted again"}`);
  const counted = Boolean(GA_MEASUREMENT_ID) && window.location.hostname === PRODUCTION_HOST && !optedOut;
  const gpc = (navigator as Navigator & { globalPrivacyControl?: boolean }).globalPrivacyControl === true;
  const stored = read(CONSENT_KEY);
  const consent: Consent = gpc || stored === "denied" ? "denied" : stored === "granted" ? "granted"
    : needsConsentPrompt(Intl.DateTimeFormat().resolvedOptions().timeZone) ? "pending" : "granted";
  return { consent, optedOut, counted };
}

function snapshot(): Snapshot {
  if (state === null) state = initial();
  return state;
}

export function setConsent(value: "granted" | "denied") {
  write(CONSENT_KEY, value);
  state = { ...snapshot(), consent: value };
  for (const l of listeners) l();
}

export function useAnalytics(): Snapshot {
  return useSyncExternalStore(
    (l) => {
      listeners.add(l);
      return () => listeners.delete(l);
    },
    snapshot,
    () => SERVER,
  );
}
