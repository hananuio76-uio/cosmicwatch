"use client";

import { useCosmicWatch } from "@/components/cw/store";
import { PageFooter } from "@/components/cw/shell";
import { LoadingView, ErrorView, CosmicLoader } from "@/components/cw/ui";
import { OverviewView } from "@/components/cw/views/overview";
import { Intel3DView } from "@/components/cw/views/intel3d";
import { DistanceView } from "@/components/cw/views/distance";
import { VelocityView } from "@/components/cw/views/velocity";
import { CorrelationView } from "@/components/cw/views/correlation";
import { ExplorerView } from "@/components/cw/views/explorer";
import { QualityView } from "@/components/cw/views/quality";
import { AboutView } from "@/components/cw/views/about";

export function DashboardBody() {
  const { loading, error, view, retry } = useCosmicWatch();

  let content: React.ReactNode;
  if (loading) {
    content = <CosmicLoader label="Aligning with the asteroid_approaches dataset…" />;
  } else if (error) {
    content = <ErrorView message={error} onRetry={retry} />;
  } else {
    switch (view) {
      case "overview":
        content = <OverviewView />;
        break;
      case "intel3d":
        content = <Intel3DView />;
        break;
      case "distance":
        content = <DistanceView />;
        break;
      case "velocity":
        content = <VelocityView />;
        break;
      case "correlation":
        content = <CorrelationView />;
        break;
      case "explorer":
        content = <ExplorerView />;
        break;
      case "quality":
        content = <QualityView />;
        break;
      case "about":
        content = <AboutView />;
        break;
    }
  }

  return (
    <>
      {content}
      <PageFooter />
    </>
  );
}
