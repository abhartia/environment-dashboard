import { describe, expect, it } from "vitest";

import { needsConsentPrompt, parseOptOutParam } from "./analytics";

describe("parseOptOutParam", () => {
  it("reads off and on", () => {
    expect(parseOptOutParam("?envdash_analytics=off")).toBe(true);
    expect(parseOptOutParam("?v=ev&envdash_analytics=on")).toBe(false);
  });
  it("ignores an absent or unrecognised value, so a typo never stops counting", () => {
    expect(parseOptOutParam("?v=ev")).toBeNull();
    expect(parseOptOutParam("?envdash_analytics=of")).toBeNull();
  });
});

describe("needsConsentPrompt", () => {
  it("asks in EEA, UK and Swiss zones and nowhere else", () => {
    expect(needsConsentPrompt("Europe/London")).toBe(true);
    expect(needsConsentPrompt("Europe/Zurich")).toBe(true);
    expect(needsConsentPrompt("America/New_York")).toBe(false);
    expect(needsConsentPrompt("Asia/Kolkata")).toBe(false);
  });
});
