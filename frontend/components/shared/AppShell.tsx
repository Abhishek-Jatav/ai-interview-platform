"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";

import { Waveform } from "@/components/ui/Waveform";
import { ThemeToggle } from "@/components/shared/ThemeToggle";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/utils/cn";

const NAV_LINKS = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/meetings", label: "Meetings" },
  { href: "/search", label: "Search" },
  { href: "/analytics", label: "Analytics" },
];

export function AppShell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  return (
    <div className="min-h-screen bg-[var(--color-bg)]">
      <header className="border-b border-[var(--color-border)]">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-8">
            <Link href="/dashboard" className="flex items-center gap-2">
              <Waveform state="idle" size="sm" />
              <span className="font-display text-lg font-semibold text-[var(--color-text)]">Meeting Intelligence</span>
            </Link>
            <nav className="hidden gap-1 sm:flex">
              {NAV_LINKS.map((link) => {
                const isActive = pathname.startsWith(link.href);
                return (
                  <Link
                    key={link.href}
                    href={link.href}
                    className={cn(
                      "rounded-card px-3 py-1.5 text-sm font-medium transition-colors",
                      isActive
                        ? "bg-amber-500/15 text-amber-600 dark:text-amber-400"
                        : "text-[var(--color-muted)] hover:text-[var(--color-text)]"
                    )}
                  >
                    {link.label}
                  </Link>
                );
              })}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <ThemeToggle />
            {user ? (
              <div className="hidden items-center gap-3 sm:flex">
                <span className="text-sm text-[var(--color-muted)]">{user.name}</span>
                <button
                  type="button"
                  onClick={() => logout()}
                  className="text-sm font-medium text-[var(--color-text)] hover:text-amber-500"
                >
                  Log out
                </button>
              </div>
            ) : null}
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-6 py-8">{children}</main>
    </div>
  );
}
