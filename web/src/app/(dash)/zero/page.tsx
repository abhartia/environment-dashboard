import type { Metadata } from "next";

import { ChapterPage } from "@/components/dash/chapter-page";
import { chapterMeta } from "@/lib/dash/meta";

export const metadata: Metadata = {
  title: chapterMeta("zero").title,
  description:
    "Emissions by activity from Bill Gates's How to Avoid a Climate Disaster, and his questions on cement, power, space and cost. Every number links to its source.",
  alternates: { canonical: "/zero" },
};

export default function ZeroPage() {
  return <ChapterPage slug="zero" />;
}
