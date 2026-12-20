import "server-only";

import { CHAPTERS } from "@/lib/dash/chapters";
import { crossHref } from "@/lib/dash/href";
import { CHAPTER_META } from "@/lib/dash/meta";

/** A dashboard view that shows an indicator: where it opens and its path from the chapter, as the breadcrumb names it. */
export type ViewLink = { href: string; chapter: string; path: string[] };

let index: Map<string, ViewLink[]> | null = null;

const ORDER: { slug: string; title: string }[] = [...CHAPTER_META, { slug: "future", title: "The future" }];

/**
 * For each indicator, the shallowest view in each chapter that shows it, in the chapters' reading order. Built once per
 * build process by walking every published node (the same nodes the /dash-data files are written from). The future's
 * views are the home page's future mode, named as its switch names it.
 */
function viewIndex(): Map<string, ViewLink[]> {
  if (index) return index;
  const best = new Map<string, Map<string, { depth: number; link: ViewLink }>>();
  for (const { slug, title } of ORDER) {
    const c = CHAPTERS[slug];
    for (const id of c.ids()) {
      const node = c.node(id);
      const depth = node.trail.length;
      for (const ind of node.indicators) {
        const byChapter = best.get(ind) ?? new Map();
        const held = byChapter.get(slug);
        if (!held || depth < held.depth) {
          const href = crossHref(`${slug}:${id}`);
          if (!href) throw new Error(`views: ${slug}:${id} has no URL`);
          byChapter.set(slug, { depth, link: { href, chapter: title, path: [...node.trail.map((t) => t.crumb), node.crumb] } });
        }
        best.set(ind, byChapter);
      }
    }
  }
  index = new Map(
    [...best].map(([ind, byChapter]) => [ind, ORDER.flatMap(({ slug }) => byChapter.get(slug)?.link ?? [])]),
  );
  return index;
}

/** The dashboard views that show this indicator, one per chapter; empty when no chapter shows it. */
export function viewsShowing(indicator: string): ViewLink[] {
  return viewIndex().get(indicator) ?? [];
}
