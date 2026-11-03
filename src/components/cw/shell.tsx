"use client";

import { useState } from "react";
import { cn } from "@/lib/utils";
import {
  LayoutDashboard,
  Ruler,
  Gauge,
  Network,
  Telescope,
  ShieldCheck,
  BookOpen,
  Orbit,
  Search,
  Menu,
  Database,
  CalendarRange,
  Satellite,
} from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { useCosmicWatch } from "./store";
import { HistoricalBadge } from "./ui";
import type { ViewId } from "@/lib/cw/types";
import type { LucideIcon } from "lucide-react";

interface NavItem {
  id: ViewId;
  label: string;
  icon: LucideIcon;
  title: string;
  description: string;
}

export const NAV_ITEMS: NavItem[] = [
  {
    id: "overview",
    label: "Overview",
    icon: LayoutDashboard,
    title: "Mission Overview",
    description:
      "High-level analytics of every recorded close approach between a near-Earth asteroid and Earth, 2024–2025.",
  },
  {
    id: "distance",
    label: "Distance Analysis",
    icon: Ruler,
    title: "Distance Analysis",
    description:
      "How close did each asteroid actually pass? Distribution, statistics, extremes and filtering — all in astronomical units (AU).",
  },
  {
    id: "velocity",
    label: "Velocity Analysis",
    icon: Gauge,
    title: "Velocity Analysis",
    description:
      "Relative velocity of close approaches in km/s, with yearly comparison, boxplot spread and IQR outlier detection.",
  },
  {
    id: "correlation",
    label: "Correlation Analysis",
    icon: Network,
    title: "Correlation Analysis",
    description:
      "Pearson correlation structure across orbital and physical parameters. Association only — no causal claims.",
  },
  {
    id: "explorer",
    label: "Asteroid Explorer",
    icon: Telescope,
    title: "Asteroid Explorer",
    description:
      "Search, filter, sort and inspect all 3,457 close-approach records. Export any filtered selection as CSV.",
  },
  {
    id: "quality",
    label: "Data Quality",
    icon: ShieldCheck,
    title: "Data Quality",
    description:
      "Validation results, missing-value profile and the full data dictionary for the asteroid_approaches table.",
  },
  {
    id: "about",
    label: "About Project",
    icon: BookOpen,
    title: "About the Project",
    description:
      "The CosmicWatch ETL pipeline: from the NASA/JPL Close-Approach Data API to SQLite, SQL analysis and this dashboard.",
  },
];

/* ---------- Logo ---------- */

function Logo() {
  return (
    <div className="flex items-center gap-3">
      <div className="relative flex h-10 w-10 items-center justify-center rounded-xl border border-cyan-400/30 bg-cyan-400/10">
        <Orbit className="h-5 w-5 text-cyan-300" />
        <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-cyan-300 shadow-[0_0_8px_rgba(34,211,238,0.9)]" />
      </div>
      <div>
        <p className="font-display text-[15px] font-bold leading-tight tracking-[0.14em] text-slate-50">
          COSMIC<span className="text-cyan-300 text-glow-cyan">WATCH</span>
        </p>
        <p className="text-[9.5px] font-medium uppercase tracking-[0.18em] text-slate-500">
          NEO Intelligence System
        </p>
      </div>
    </div>
  );
}

/* ---------- Sidebar nav list ---------- */

function NavList({ onNavigate }: { onNavigate?: () => void }) {
  const { view, setView } = useCosmicWatch();
  return (
    <nav aria-label="Main navigation" className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
      {NAV_ITEMS.map((item) => {
        const active = view === item.id;
        return (
          <button
            key={item.id}
            onClick={() => {
              setView(item.id);
              onNavigate?.();
            }}
            aria-current={active ? "page" : undefined}
            className={cn(
              "group flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-[13px] font-medium transition-all duration-150",
              active
                ? "border border-cyan-400/25 bg-cyan-400/10 text-cyan-200 shadow-[inset_0_0_18px_rgba(34,211,238,0.06)]"
                : "border border-transparent text-slate-400 hover:bg-slate-800/40 hover:text-slate-200"
            )}
          >
            <item.icon
              className={cn(
                "h-4 w-4 shrink-0 transition-colors",
                active ? "text-cyan-300" : "text-slate-500 group-hover:text-slate-300"
              )}
            />
            <span className="flex-1">{item.label}</span>
            {active && <span className="h-1.5 w-1.5 rounded-full bg-cyan-300 shadow-[0_0_6px_rgba(34,211,238,0.8)]" />}
          </button>
        );
      })}
    </nav>
  );
}

/* ---------- Sidebar footer (data provenance) ---------- */

function SidebarFooter() {
  const { meta } = useCosmicWatch();
  return (
    <div className="border-t border-slate-800/70 p-4">
      <div className="rounded-xl border border-slate-700/50 bg-slate-900/50 p-3.5">
        <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.1em] text-slate-400">
          <Satellite className="h-3.5 w-3.5 text-emerald-300" />
          Data source
        </div>
        <p className="mt-1.5 text-[11.5px] leading-relaxed text-slate-500">
          NASA/JPL Close-Approach Data API
          <br />
          <span className="text-slate-600">ssd-api.jpl.nasa.gov/cad.api</span>
        </p>
        <div className="mt-3 space-y-1.5 text-[11px] text-slate-500">
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1.5">
              <CalendarRange className="h-3 w-3 text-slate-600" /> Dataset period
            </span>
            <span className="font-medium text-slate-300 tabular">
              {meta ? `${meta.yearMin}–${meta.yearMax}` : "2024–2025"}
            </span>
          </div>
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1.5">
              <Database className="h-3 w-3 text-slate-600" /> Records
            </span>
            <span className="font-medium text-slate-300 tabular">
              {meta ? meta.total.toLocaleString("en-US") : "3,457"}
            </span>
          </div>
        </div>
        <HistoricalBadge className="mt-3 w-full justify-center" />
      </div>
    </div>
  );
}

/* ---------- Sidebar (desktop) ---------- */

function Sidebar() {
  return (
    <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 flex-col border-r border-slate-800/70 bg-[#060a16]/95 backdrop-blur lg:flex">
      <div className="border-b border-slate-800/70 px-5 py-5">
        <Logo />
      </div>
      <NavList />
      <SidebarFooter />
    </aside>
  );
}

/* ---------- Header ---------- */

function Header() {
  const { view, meta, searchAndGo } = useCosmicWatch();
  const [query, setQuery] = useState("");
  const [mobileOpen, setMobileOpen] = useState(false);
  const item = NAV_ITEMS.find((n) => n.id === view) ?? NAV_ITEMS[0];

  return (
    <header className="sticky top-0 z-20 border-b border-slate-800/70 bg-[#04060d]/85 backdrop-blur-md">
      <div className="flex items-center gap-3 px-4 py-3.5 sm:px-6">
        {/* Mobile menu */}
        <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
          <SheetTrigger asChild>
            <Button
              variant="ghost"
              size="icon"
              className="text-slate-400 hover:text-slate-100 lg:hidden"
              aria-label="Open navigation menu"
            >
              <Menu className="h-5 w-5" />
            </Button>
          </SheetTrigger>
          <SheetContent side="left" className="w-72 border-slate-800 bg-[#060a16] p-0">
            <SheetTitle className="sr-only">Navigation</SheetTitle>
            <div className="flex h-full flex-col">
              <div className="border-b border-slate-800/70 px-5 py-5">
                <Logo />
              </div>
              <NavList onNavigate={() => setMobileOpen(false)} />
              <SidebarFooter />
            </div>
          </SheetContent>
        </Sheet>

        <div className="min-w-0 flex-1">
          <h1 className="truncate font-display text-base font-semibold tracking-wide text-slate-100 sm:text-lg">
            {item.title}
          </h1>
          <p className="hidden truncate text-xs text-slate-500 md:block">{item.description}</p>
        </div>

        {/* Right side controls */}
        <div className="flex items-center gap-2 sm:gap-3">
          <div className="hidden items-center gap-2 rounded-lg border border-slate-700/50 bg-slate-900/60 px-3 py-1.5 xl:flex">
            <CalendarRange className="h-3.5 w-3.5 text-cyan-300/80" />
            <span className="text-[11px] font-medium text-slate-400 tabular">
              {meta ? `${meta.yearMin} – ${meta.yearMax}` : "2024 – 2025"}
            </span>
            <span className="h-3 w-px bg-slate-700" />
            <Database className="h-3.5 w-3.5 text-violet-300/80" />
            <span className="text-[11px] font-medium text-slate-400 tabular">
              {meta ? `${meta.total.toLocaleString("en-US")} records` : "3,457 records"}
            </span>
          </div>

          <form
            role="search"
            onSubmit={(e) => {
              e.preventDefault();
              searchAndGo(query.trim());
            }}
            className="relative"
          >
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-slate-500" />
            <Input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search designation…"
              aria-label="Search asteroid designation"
              className="h-8.5 w-40 border-slate-700/60 bg-slate-900/60 pl-8 text-xs text-slate-200 placeholder:text-slate-600 focus-visible:ring-cyan-400/40 sm:w-52"
            />
          </form>

          <HistoricalBadge className="hidden sm:inline-flex" />
        </div>
      </div>
    </header>
  );
}

/* ---------- Page footer ---------- */

export function PageFooter() {
  return (
    <footer className="mt-10 border-t border-slate-800/60 py-5 text-center">
      <p className="text-[11px] leading-relaxed text-slate-600">
        CosmicWatch · Near-Earth Object Intelligence System — built on the NASA/JPL SBDB
        Close-Approach Data API. Historical dataset (2024–2025), not a live tracking feed. No
        collision predictions or impact-risk assessments are made by this project.
      </p>
    </footer>
  );
}

/* ---------- Shell ---------- */

export function Shell({ children }: { children: React.ReactNode }) {
  return (
    <div className="relative min-h-screen">
      <div className="cosmic-backdrop" aria-hidden />
      <div className="cosmic-stars" aria-hidden />
      <Sidebar />
      <div className="relative z-10 lg:pl-64">
        <Header />
        <main className="mx-auto w-full max-w-[1500px] px-4 py-6 sm:px-6">{children}</main>
      </div>
    </div>
  );
}
