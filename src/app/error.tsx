"use client";

import { useEffect } from "react";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("CosmicWatch route error:", error);
  }, [error]);

  return (
    <div className="flex h-screen flex-col items-center justify-center gap-3 text-center px-4">
      <h2 className="text-slate-100 font-display font-bold">Dataset unavailable</h2>
      <p className="text-slate-400">
        Could not load the asteroid close-approach data. This may be a temporary
        issue with the data source.
      </p>
      <button
        onClick={() => reset()}
        className="px-4 py-2 rounded-lg border border-emerald-400/30 bg-emerald-400/10 text-emerald-300 font-medium hover:bg-emerald-400/20 transition-colors"
      >
        Try again
      </button>
    </div>
  );
}