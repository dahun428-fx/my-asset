import { AppShell } from "@/components/shell/AppShell";
import { DashboardPage } from "@/components/dashboard/DashboardPage";
import { buildDashboardViewModel } from "@/lib/portfolio-view-model";
import { loadPortfolio } from "@/lib/server/portfolio-service";

export default async function HomePage() {
  const data = await loadPortfolio();
  const model = buildDashboardViewModel(data.snapshot, data.history);

  return (
    <AppShell>
      <DashboardPage model={model} />
    </AppShell>
  );
}
