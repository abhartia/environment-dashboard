import type { Metadata } from "next";

import { AnalyticsChoice } from "@/components/site/analytics";
import { ProsePage } from "@/components/site/prose-page";
import { canonical } from "@/lib/site-url";

export const metadata: Metadata = {
  title: "Privacy",
  description: "What this site counts about visits, the Google Analytics cookies it asks about, and how to turn them off.",
  alternates: canonical("/privacy"),
};

export default function Page() {
  return (
    <ProsePage eyebrow="Privacy" title="Privacy">
      <p>
        The site has no accounts, no forms and no advertising. It counts visits in two ways, so we can see which
        questions people come with and which pages help them.
      </p>
      <p>
        Cloudflare Web Analytics counts every page view without cookies or local storage and does not fingerprint
        visitors. It records which page was viewed, the referring site, the country and the browser type, in
        aggregate.
      </p>
      <p>
        Google Analytics adds how long pages are read, which views of a chart are opened and whether a visitor comes
        back. It sets first-party cookies to tell one visit from the next. If your browser is set to a European
        Economic Area, United Kingdom or Swiss time zone, it is off until you say yes. Elsewhere it is on unless you
        turn it off. It is always off when your browser sends Global Privacy Control. Advertising features and
        Google signals are off, and nothing you type is sent.
      </p>
      <AnalyticsChoice />
      <p>
        Calculators run entirely in your browser. What you type into them is not sent anywhere, stored, or put in the
        page address. The country you last picked in a chart, and your analytics choice, are remembered in your own
        browser only; clearing your browser data removes them.
      </p>
      <p>
        “Report a problem” links open GitHub, which has its own privacy policy. Email to the site address is read by
        the person who runs it and is not shared.
      </p>
    </ProsePage>
  );
}
