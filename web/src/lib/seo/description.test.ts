import { describe, expect, it } from "vitest";

import { MAX_DESCRIPTION, metaDescription } from "./description";

describe("metaDescription", () => {
  it("keeps text that fits", () => {
    const text = "Electricity the world used each year since 2000, in terawatt-hours, as published by Ember.";
    expect(metaDescription(text)).toBe(text);
  });

  it("cuts long text at a word boundary with an ellipsis", () => {
    const text =
      "The UK's consumption-based greenhouse gas footprint divided by its population, as published by Defra, in tonnes of carbon dioxide equivalent per person per year. It counts emissions anywhere in the world.";
    const out = metaDescription(text);
    expect(out.length).toBeLessThanOrEqual(MAX_DESCRIPTION + 1);
    expect(out.endsWith("…")).toBe(true);
    expect(text.startsWith(out.slice(0, -1))).toBe(true);
    expect(text[out.length - 1]).toBe(" ");
  });

  it("never ends on a number cut from its words", () => {
    // The 160-character cut falls just after "134": the number goes with the cut, not alone at the end.
    const lead = "a".repeat(135);
    const text = `${lead} in the world and in 134 countries and territories, from a study.`;
    expect(text.slice(0, MAX_DESCRIPTION).endsWith(" 134 ")).toBe(true);
    expect(metaDescription(text)).toBe(`${lead} in the world…`);
  });

  it("refuses empty text", () => {
    expect(() => metaDescription("  ")).toThrow();
  });
});
