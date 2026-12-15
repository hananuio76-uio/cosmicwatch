"use client";

import { useEffect } from "react";
import { RefreshCw, AlertTriangle, Home } from "lucide-react";
import { Button } from "@/components/ui/button";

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
    <div className="flex min-h-screen flex-col items-center justify-center gap-6 px-4">
      <div className="flex flex-col items-center gap-4 text-center">
        <div className="flex h-16 w-16 items-center justify-center rounded-full border border-destructive/30 bg-destructive/10">
          <AlertTriangle className="h-8 w-8 text-destructive" />
        </div>
        <h2 className="text-slate-100 font-display font-bold text-2xl">Something went wrong</h2>
        <p className="max-w-sm text-slate-400">
          Could not load the asteroid close-approach data. This may be a temporary
          issue with the data source or a network problem.
        </p>
        <div className="flex flex-col gap-3 sm:flex-row">
          <Button
            onClick={() => reset()}
            className="w-full sm:w-auto"
            size="lg"
          >
            <RefreshCw className="mr-2 h-4 w-4" />
            Try again
          </Button>
          <Button
            variant="outline"
            onClick={() => window.location.href = "/"}
            className="w-full sm:w-auto"
            size="lg"
          >
            <Home className="mr-2 h-4 w-4" />
            Back to dashboard
          </Button>
        </div>
        {process.env.NODE_ENV === "development" && (
          <details className="mt-6 w-full max-w-md text-left">
            <summary className="cursor-pointer text-xs text-slate-500">
              Error details (development only)
            </summary>
            <pre className="mt-2 overflow-auto rounded-lg border border-slate-700 bg-slate-900/60 p-3 text-[10px] text-slate-300">
              {error.message}
              {error.digest && `\nDigest: ${error.digest}`}
            </pre>
          </details>
        )}
      </div>
    </div>
  );
}