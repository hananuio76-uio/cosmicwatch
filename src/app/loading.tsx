import { Orbit } from "lucide-react";

export default function Loading() {
  return (
    <div className="flex h-screen flex-col items-center justify-center gap-3">
      <div className="relative h-12 w-12">
        <div className="absolute left-1/2 top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full bg-emerald-300/90 shadow-[0_0_18px_rgba(32,201,104,0.6)]" />
        <div className="absolute inset-0 animate-spin rounded-full border border-emerald-300/25 [animation-duration:2.4s]" />
      </div>
      <p className="text-[11px] text-slate-500">Loading CosmicWatch dataset…</p>
    </div>
  );
}