"use client";

import { cn } from "@/lib/utils";
import type { LucideIcon } from "lucide-react";
import { RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";

/* Accent types used across cards */
export type Accent = "cyan" | "violet" | "emerald" | "amber" | "rose";

export const accentText: Record<Accent, string> = {
  cyan: "text-cyan-300",
  violet: "text-violet-300",
  emerald: "text-emerald-300",
  amber: "text-amber-300",
  rose: "text-rose-300",
};

export const accentBg: Record<Accent, string> = {
  cyan: "bg-cyan-400/10 text-cyan-300 border-cyan-400/25",
  violet: "bg-violet-400/10 text-violet-300 border-violet-400/25",
  emerald: "bg-emerald-400/10 text-emerald-300 border-emerald-400/25",
  amber: "bg-amber-400/10 text-amber-300 border-amber-400/25",
  rose: "bg-rose-400/10 text-rose-300 border-rose-400/25",
};

export const chartColor: Record<Accent, string> = {
  cyan: "#22d3ee",
  violet: "#a78bfa",
  emerald: "#34d399",
  amber: "#fbbf24",
  rose: "#fb7185",
};

/* ---------- Panel: standard card container ---------- */

export function Panel({
  title,
  description,
  icon: Icon,
  accent = "cyan",
  right,
  children,
  className,
  bodyClassName,
  glow,
}: {
  title?: string;
  description?: string;
  icon?: LucideIcon;
  accent?: Accent;
  right?: React.ReactNode;
  children: React.ReactNode;
  className?: string;
  bodyClassName?: string;
  glow?: boolean;
}) {
  return (
    <section
      className={cn(
        "panel overflow-hidden",
        glow && accent === "cyan" && "panel-glow-cyan",
        glow && accent === "violet" && "panel-glow-violet",
        glow && accent === "emerald" && "panel-glow-emerald",
        className
      )}
    >
      {(title || right) && (
        <header className="flex items-start justify-between gap-4 px-5 pt-5 pb-3 sm:px-6">
          <div className="flex items-start gap-3 min-w-0">
            {Icon && (
              <span
                className={cn(
                  "mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border",
                  accentBg[accent]
                )}
              >
                <Icon className="h-4.5 w-4.5" />
              </span>
            )}
            <div className="min-w-0">
              <h2 className="font-display text-[15px] font-semibold tracking-wide text-slate-100">
                {title}
              </h2>
              {description && (
                <p className="mt-0.5 text-xs leading-relaxed text-slate-400">{description}</p>
              )}
            </div>
          </div>
          {right && <div className="shrink-0">{right}</div>}
        </header>
      )}
      <div className={cn("px-5 pb-5 sm:px-6", bodyClassName)}>{children}</div>
    </section>
  );
}

/* ---------- KPI card ---------- */

export function KpiCard({
  label,
  value,
  unit,
  description,
  icon: Icon,
  accent = "cyan",
  footer,
}: {
  label: string;
  value: string;
  unit?: string;
  description: string;
  icon: LucideIcon;
  accent?: Accent;
  footer?: React.ReactNode;
}) {
  return (
    <div className="panel group relative overflow-hidden p-5 transition-colors duration-200 hover:border-cyan-400/30">
      <div
        className={cn(
          "pointer-events-none absolute -right-8 -top-8 h-24 w-24 rounded-full blur-2xl opacity-20 transition-opacity group-hover:opacity-40",
          accent === "cyan" && "bg-cyan-400",
          accent === "violet" && "bg-violet-400",
          accent === "emerald" && "bg-emerald-400",
          accent === "amber" && "bg-amber-400",
          accent === "rose" && "bg-rose-400"
        )}
      />
      <div className="flex items-center justify-between gap-3">
        <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
          {label}
        </p>
        <span className={cn("flex h-8 w-8 items-center justify-center rounded-lg border", accentBg[accent])}>
          <Icon className="h-4 w-4" />
        </span>
      </div>
      <div className="mt-3 flex items-baseline gap-1.5">
        <span className="font-display text-[26px] font-bold leading-none tracking-tight text-slate-50 tabular">
          {value}
        </span>
        {unit && <span className="text-xs font-medium text-slate-400">{unit}</span>}
      </div>
      <p className="mt-2 text-[11.5px] leading-relaxed text-slate-500">{description}</p>
      {footer && <div className="mt-3">{footer}</div>}
    </div>
  );
}

/* ---------- Stat tile (smaller than KPI) ---------- */

export function StatTile({
  label,
  value,
  sub,
  accent = "cyan",
}: {
  label: string;
  value: string;
  sub?: string;
  accent?: Accent;
}) {
  return (
    <div className="rounded-xl border border-slate-700/40 bg-slate-900/40 p-4">
      <p className="text-[10.5px] font-semibold uppercase tracking-[0.12em] text-slate-500">{label}</p>
      <p className={cn("mt-1.5 font-display text-lg font-bold tabular", accentText[accent])}>{value}</p>
      {sub && <p className="mt-0.5 text-[11px] text-slate-500">{sub}</p>}
    </div>
  );
}

/* ---------- Historical-data badge ---------- */

export function HistoricalBadge({ className }: { className?: string }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full border border-amber-400/30 bg-amber-400/10 px-2.5 py-1 text-[10.5px] font-semibold uppercase tracking-[0.1em] text-amber-300",
        className
      )}
      title="Static historical dataset extracted from the NASA/JPL CAD API — not a live feed"
    >
      <span className="cw-pulse h-1.5 w-1.5 rounded-full bg-amber-300" />
      Historical dataset
    </span>
  );
}

/* ---------- Empty state ---------- */

export function EmptyState({
  title,
  message,
  actionLabel,
  onAction,
  icon: Icon,
}: {
  title: string;
  message: string;
  actionLabel?: string;
  onAction?: () => void;
  icon?: LucideIcon;
}) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-slate-700/60 bg-slate-900/20 px-6 py-12 text-center">
      {Icon && <Icon className="mb-3 h-8 w-8 text-slate-600" />}
      <p className="font-display text-sm font-semibold text-slate-300">{title}</p>
      <p className="mt-1 max-w-sm text-xs leading-relaxed text-slate-500">{message}</p>
      {actionLabel && onAction && (
        <Button variant="outline" size="sm" onClick={onAction} className="mt-4 border-slate-600/60">
          <RotateCcw className="mr-1.5 h-3.5 w-3.5" />
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

/* ---------- Loading skeleton blocks ---------- */

export function SkeletonPanel({ className }: { className?: string }) {
  return (
    <div className={cn("panel p-6", className)}>
      <div className="mb-4 h-4 w-40 animate-pulse rounded bg-slate-700/40" />
      <div className="h-48 animate-pulse rounded-lg bg-slate-800/40" />
    </div>
  );
}

export function LoadingView({ label }: { label: string }) {
  return (
    <div className="cw-fade-up space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="panel p-5">
            <div className="mb-3 h-3 w-24 animate-pulse rounded bg-slate-700/40" />
            <div className="h-7 w-28 animate-pulse rounded bg-slate-700/50" />
            <div className="mt-3 h-2.5 w-full animate-pulse rounded bg-slate-800/60" />
          </div>
        ))}
      </div>
      <SkeletonPanel />
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <SkeletonPanel />
        <SkeletonPanel />
      </div>
      <p className="text-center text-xs text-slate-500">{label}</p>
    </div>
  );
}

/* ---------- Error state ---------- */

export function ErrorView({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div className="panel mx-auto max-w-lg p-10 text-center">
      <p className="font-display text-lg font-semibold text-rose-300">Data loading failed</p>
      <p className="mt-2 text-sm text-slate-400">{message}</p>
      <Button onClick={onRetry} className="mt-6 bg-cyan-500 text-slate-950 hover:bg-cyan-400">
        <RotateCcw className="mr-2 h-4 w-4" /> Retry
      </Button>
    </div>
  );
}
