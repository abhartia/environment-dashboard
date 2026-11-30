import Link from "next/link";

import { Container } from "@/components/site/container";
import { MobileNav } from "@/components/site/mobile-nav";
import { NavLinks } from "@/components/site/nav-links";
import { SiteSearch } from "@/components/site/site-search";
import { Mark, Wordmark } from "@/components/site/wordmark";
import { FOOTER_NAV } from "@/lib/site";
import { cn } from "@/lib/utils";

/** The hubs every data and source page hangs from, then About (which carries the disclaimers). */
const HEADER_LINKS = FOOTER_NAV.filter((n) => n.href === "/data" || n.href === "/sources" || n.href === "/about");

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 h-14 shrink-0 border-b border-border bg-background/90 backdrop-blur supports-[backdrop-filter]:bg-background/75">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:z-50 focus:rounded-md focus:bg-primary focus:px-3 focus:py-2 focus:text-sm focus:text-primary-foreground"
      >
        Skip to content
      </a>
      <Container className="flex h-full max-w-7xl items-center gap-6">
        <Link href="/" className="flex items-center gap-2.5" aria-label="Environment Dashboard home">
          <Mark />
          <Wordmark />
        </Link>
        <NavLinks />
        <div className="ml-auto flex items-center gap-1">
          {/* Server-rendered, unlike the menu sheet (fetched on first open): without these the /data and /sources
              hubs had no crawlable link, and Google reported both "unknown" on 2026-11-30. check-build requires them. */}
          {/* Between xl and 1440px the chapter nav leaves no room (measured: 11px overflow at 1280), so the hubs are
              hidden there; the markup, which is what crawlers read, is the same at every width. */}
          {HEADER_LINKS.map((n) => (
            <Link
              key={n.href}
              href={n.href}
              className={cn(
                "hidden px-2 text-sm text-muted-foreground hover:text-foreground sm:inline",
                n.href !== "/about" && "xl:max-[1439px]:hidden",
              )}
            >
              {n.label}
            </Link>
          ))}
          <SiteSearch />
          <MobileNav />
        </div>
      </Container>
    </header>
  );
}
