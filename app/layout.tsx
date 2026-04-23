import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

const heroSentence =
  "12 iterations · Symptom2Disease · 0.69 → 1.00 accuracy · $0.73 total · Kimi K2.6 proposer";

export const metadata: Metadata = {
  title: "KimiHarness Replay — Meta-Harness search visualized",
  description: heroSentence,
  metadataBase: new URL("https://metaharness-replay.vercel.app"),
  twitter: {
    card: "summary_large_image",
    title: "KimiHarness Replay — Meta-Harness search visualized",
    description: heroSentence,
  },
  openGraph: {
    title: "KimiHarness Replay — Meta-Harness search visualized",
    description: heroSentence,
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
