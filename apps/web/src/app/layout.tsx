import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";
import { Geist } from "next/font/google";
import { cn } from "@/lib/utils";

const geist = Geist({subsets:['latin'],variable:'--font-sans'});

export const metadata: Metadata = {
  title: "Storyteller",
  description: "Narrative Intelligence Platform",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={cn("font-sans", geist.variable)}>
      <body>
        <div className="shell">
          <div className="shell__frame">
            <header className="shell__header">
              <div>
                <div className="shell__brand">Narrative Intelligence Platform</div>
                <strong>Storyteller</strong>
              </div>
              <nav className="shell__nav" aria-label="Primary">
                <Link href="/">Overview</Link>
                <Link href="/projects/new">New project</Link>
                <Link href="/projects">Projects</Link>
              </nav>
            </header>
            <main>{children}</main>
          </div>
        </div>
      </body>
    </html>
  );
}
