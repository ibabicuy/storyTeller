"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { Button } from "@/components/ui/button";

const NAV = [
  { href: "/", label: "Home" },
  { href: "/projects/new", label: "New project" },
  { href: "/projects", label: "Projects" },
];

export function ShellNav() {
  const pathname = usePathname();

  return (
    <nav className="flex items-center gap-2" aria-label="Primary">
      {NAV.map((item) => {
        const active =
          item.href === "/"
            ? pathname === "/"
            : pathname?.startsWith(item.href) ?? false;
        return (
          <Button key={item.href} variant="ghost" asChild>
            <Link
              href={item.href}
              data-active={active ? "true" : undefined}
              className="data-[active=true]:bg-[--accent] data-[active=true]:text-[--accent-foreground]"
            >
              {item.label}
            </Link>
          </Button>
        );
      })}
    </nav>
  );
}
