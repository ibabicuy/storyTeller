"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV = [
  { href: "/", label: "Home" },
  { href: "/projects", label: "Projects" },
  { href: "/projects/new", label: "New project" },
];

function isActive(pathname: string | null, href: string): boolean {
  if (!pathname) return false;
  if (href === "/") return pathname === "/";
  if (href === "/projects") {
    // Match /projects exactly or nested project routes, but NOT /projects/new
    if (pathname === "/projects/new") return false;
    return pathname === "/projects" || pathname.startsWith("/projects/");
  }
  if (href === "/projects/new") return pathname === "/projects/new";
  return pathname.startsWith(href);
}

export function ShellNav() {
  const pathname = usePathname();

  return (
    <nav aria-label="Primary">
      <div
        role="tablist"
        className="inline-flex items-center gap-1 rounded-full border border-border bg-muted p-1 shadow-[var(--shadow-ambient)]"
      >
        {NAV.map((item) => {
          const active = isActive(pathname, item.href);
          return (
            <Link
              key={item.href}
              href={item.href}
              role="tab"
              aria-selected={active}
              aria-current={active ? "page" : undefined}
              data-active={active ? "true" : undefined}
              className={[
                "relative inline-flex items-center justify-center rounded-full px-4 py-1.5 text-sm font-medium no-underline",
                "transition-colors duration-200 outline-none",
                "focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background",
                active
                  ? "bg-primary text-primary-foreground shadow-[var(--shadow-ambient)]"
                  : "text-muted-foreground hover:text-foreground hover:bg-background/60",
              ].join(" ")}
            >
              {item.label}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
