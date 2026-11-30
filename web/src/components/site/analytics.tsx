"use client";

import Link from "next/link";
import Script from "next/script";
import { useEffect } from "react";

import { Button } from "@/components/ui/button";
import { GA_MEASUREMENT_ID, setConsent, useAnalytics } from "@/lib/analytics";

declare global {
  interface Window {
    gtag?: (...args: unknown[]) => void;
  }
}

/** Loads gtag on the production host only, with Consent Mode denied until the visitor's choice says otherwise. */
export function Analytics() {
  const { consent, counted, optedOut } = useAnalytics();

  useEffect(() => {
    // Google's own switch, for a page that loaded gtag before the operator opted out.
    if (optedOut && GA_MEASUREMENT_ID) (window as unknown as Record<string, unknown>)[`ga-disable-${GA_MEASUREMENT_ID}`] = true;
  }, [optedOut]);

  useEffect(() => {
    if (!counted || consent === "pending" || !window.gtag) return;
    window.gtag("consent", "update", { analytics_storage: consent });
  }, [consent, counted]);

  if (!counted) return null;
  return (
    <>
      <Script id="ga-consent" strategy="afterInteractive">
        {`window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}window.gtag=gtag;
gtag('consent','default',{analytics_storage:${JSON.stringify(consent === "granted" ? "granted" : "denied")},ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
gtag('js',new Date());gtag('config',${JSON.stringify(GA_MEASUREMENT_ID)});`}
      </Script>
      <Script src={`https://www.googletagmanager.com/gtag/js?id=${GA_MEASUREMENT_ID}`} strategy="afterInteractive" />
      {consent === "pending" ? <ConsentBanner /> : null}
    </>
  );
}

function ConsentBanner() {
  return (
    <div
      role="region"
      aria-label="Analytics cookies"
      className="fixed inset-x-0 bottom-0 z-50 border-t bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/85"
    >
      <div className="mx-auto flex max-w-5xl flex-col gap-3 px-4 py-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-muted-foreground">
          May this site count your visit with Google Analytics? It sets cookies to tell one visit from the next and is
          used only to see which pages people read. <Link href="/privacy" className="underline underline-offset-2">Privacy</Link>
        </p>
        <div className="flex shrink-0 gap-2">
          <Button variant="outline" size="sm" onClick={() => setConsent("denied")}>No</Button>
          <Button size="sm" onClick={() => setConsent("granted")}>Yes</Button>
        </div>
      </div>
    </div>
  );
}

/** The privacy page's switch: withdrawing is as easy as agreeing. */
export function AnalyticsChoice() {
  const { consent, counted } = useAnalytics();
  if (!counted) return <p>Analytics is off in this browser or on this copy of the site.</p>;
  return (
    <p className="flex flex-wrap items-center gap-3">
      <span>Google Analytics in this browser: {consent === "granted" ? "on" : consent === "denied" ? "off" : "not chosen yet"}.</span>
      {consent === "granted" ? (
        <Button variant="outline" size="sm" onClick={() => setConsent("denied")}>Turn off</Button>
      ) : (
        <Button variant="outline" size="sm" onClick={() => setConsent("granted")}>Turn on</Button>
      )}
    </p>
  );
}
