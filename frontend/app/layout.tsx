import type { Metadata } from "next";

import { BackendWakeUp } from "@/components/shared/BackendWakeUp";
import { AuthProvider } from "@/context/AuthContext";
import { ThemeProvider } from "@/context/ThemeContext";
import { ToastProvider } from "@/context/ToastContext";

import "./globals.css";

export const metadata: Metadata = {
  title: "AI Meeting Intelligence Platform",
  description:
    "Turn recorded meetings into transcripts, summaries, action items, decisions, and searchable knowledge.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        {/* eslint-disable-next-line @next/next/no-page-custom-font -- this rule targets Pages Router _document.js; app/layout.tsx is the correct App Router place for global fonts */}
        <link
          href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700&family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="font-body antialiased">
        <ThemeProvider>
          <ToastProvider>
            {/* <BackendWakeUp> */}
              <AuthProvider>{children}</AuthProvider>
            {/* </BackendWakeUp> */}
          </ToastProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
