import type { Metadata } from "next";

import { Card } from "@/components/ui/card";
import { Separator } from "@/components/ui/separator";
import { ShellNav } from "@/components/shell-nav";

import "./globals.css";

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
    <html lang="en">
      <body className="font-sans antialiased">
        <div className="min-h-screen bg-[--background] p-6">
          <Card className="mx-auto max-w-[1120px] rounded-3xl p-0 gap-0 shadow-[var(--shadow-elevated)] overflow-hidden">
            <header className="flex items-center justify-between gap-6 px-8 py-6">
              <div>
                <div className="text-[15px] tracking-[0.12em] uppercase text-[--muted-foreground]">
                  Narrative Intelligence Platform
                </div>
                <strong className="text-[20px] leading-[1.2]">Storyteller</strong>
              </div>
              <ShellNav />
            </header>
            <Separator />
            <main className="px-8 pb-10 pt-6 min-h-[70vh]">{children}</main>
          </Card>
        </div>
      </body>
    </html>
  );
}
