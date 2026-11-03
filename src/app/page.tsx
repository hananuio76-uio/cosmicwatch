"use client";

import { CosmicWatchProvider, useCosmicWatch } from "@/components/cw/store";
import { Shell, PageFooter } from "@/components/cw/shell";
import { LoadingView, ErrorView } from "@/components/cw/ui";
import { OverviewView } from "@/components/cw/views/overview";
import { DistanceView } from "@/components/cw/views/distance";
import { VelocityView } from "@/components/cw/views/velocity";
import { CorrelationView } from "@/components/cw/views/correlation";
import { ExplorerView } from "@/components/cw/views/explorer";
import { QualityView } from "@/components/cw/views/quality";
import { AboutView } from "@/components/cw/views/about";

function DashboardBody() {
  const { loading, error, view, retry } = useCosmicWatch();

  let content: React.ReactNode;
  if (loading) {
    content = <LoadingView label="Loading the asteroid_approaches dataset from SQLite…" />;
  } else if (error) {
    content = <ErrorView message={error} onRetry={retry} />;
  } else {
    switch (view) {
      case "overview":
        content = <OverviewView />;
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

export default function Home() {
  return (
    <CosmicWatchProvider>
      <Shell>
        <DashboardBody />
      </Shell>
    </CosmicWatchProvider>
  );
}
