import type { Metadata } from "next";
import { Albert_Sans, JetBrains_Mono } from "next/font/google";
import Script from "next/script";

import { AppChrome } from "@/components/app-chrome";
import { JsonLd } from "@/components/seo/json-ld";
import { getFooterContent, getNavigation, getSiteSettings } from "@/lib/cms/queries";
import { SiteDataProvider } from "@/lib/cms/site-data-context";
import { createRootMetadata, organizationJsonLd, websiteJsonLd } from "@/lib/seo";

import "../globals.css";

const GTM_ID = "GTM-MHNFM4ZM";

const albertSans = Albert_Sans({
  variable: "--font-albert-sans",
  subsets: ["latin"],
});

const jetbrainsMono = JetBrains_Mono({
  /* Distinct from the Tailwind theme token so `--font-jetbrains-mono` can
     safely compose: var(--font-jetbrains) + fallbacks (no circular ref). */
  variable: "--font-jetbrains",
  subsets: ["latin"],
});

export const revalidate = 60;

export async function generateMetadata(): Promise<Metadata> {
  const settings = await getSiteSettings();
  return createRootMetadata(settings.siteDescription);
}

export default async function SiteLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const [navigation, footer, settings] = await Promise.all([
    getNavigation(),
    getFooterContent(),
    getSiteSettings(),
  ]);

  return (
    <html
      lang="en"
      className={`${albertSans.variable} ${jetbrainsMono.variable} h-full`}
    >
      <head>
        <Script id="google-tag-manager" strategy="beforeInteractive">
          {`(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':
new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
})(window,document,'script','dataLayer','${GTM_ID}');`}
        </Script>
      </head>
      <body className="h-full">
        <noscript>
          <iframe
            src={`https://www.googletagmanager.com/ns.html?id=${GTM_ID}`}
            height="0"
            width="0"
            style={{ display: "none", visibility: "hidden" }}
          />
        </noscript>
        <JsonLd data={[organizationJsonLd(), websiteJsonLd()]} />
        <SiteDataProvider value={{ navigation, footer, settings }}>
          <AppChrome navigation={navigation} footer={footer}>
            {children}
          </AppChrome>
        </SiteDataProvider>
      </body>
    </html>
  );
}
