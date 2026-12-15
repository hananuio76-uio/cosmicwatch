import type { Metadata, Viewport } from "next";
import { Inter, Space_Grotesk, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { Toaster } from "@/components/ui/toaster";

const inter = Inter({
  variable: "--font-inter",
  subsets: ["latin"],
  display: "swap",
  preload: true,
});

const spaceGrotesk = Space_Grotesk({
  variable: "--font-space-grotesk",
  subsets: ["latin"],
  display: "swap",
  preload: true,
});

const jetbrains = JetBrains_Mono({
  variable: "--font-jetbrains",
  subsets: ["latin"],
  display: "swap",
  preload: true,
});

export const metadata: Metadata = {
  title: {
    default: "CosmicWatch — Near-Earth Object Intelligence System",
    template: "%s | CosmicWatch",
  },
  description:
    "Analytics dashboard for near-Earth asteroid close-approach records (2024–2025), built on the NASA/JPL Close-Approach Data API. Historical dataset — not live tracking.",
  keywords: [
    "near-Earth asteroids",
    "close approach",
    "NASA JPL",
    "asteroid data",
    "space science",
    "planetary defense",
    "NEO",
    "data visualization",
    "astronomy dashboard",
  ],
  authors: [{ name: "CosmicWatch Project" }],
  creator: "CosmicWatch Project",
  publisher: "CosmicWatch Project",
  robots: {
    index: true,
    follow: true,
  },
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://cosmicwatch.vercel.app",
    siteName: "CosmicWatch",
    title: "CosmicWatch — Near-Earth Object Intelligence System",
    description:
      "Analytics dashboard for near-Earth asteroid close-approach records (2024–2025), built on the NASA/JPL Close-Approach Data API.",
    images: [
      {
        url: "/og-image.png",
        width: 1200,
        height: 630,
        alt: "CosmicWatch Dashboard Preview",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "CosmicWatch — Near-Earth Object Intelligence System",
    description:
      "Analytics dashboard for near-Earth asteroid close-approach records (2024–2025).",
    images: ["/og-image.png"],
  },
  verification: {
    other: {
      "google-site-verification": "your-verification-code",
    },
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: dark)", color: "#080b09" },
    { media: "(prefers-color-scheme: light)", color: "#f1f4f0" },
  ],
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" crossOrigin="anonymous" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link rel="dns-prefetch" href="https://ssd-api.jpl.nasa.gov" />
      </head>
      <body
        className={`${inter.variable} ${spaceGrotesk.variable} ${jetbrains.variable} antialiased bg-background text-foreground`}
      >
        {children}
        <Toaster />
      </body>
    </html>
  );
}
