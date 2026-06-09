import { notFound } from "next/navigation";

import { AppShell } from "@/components/shell/AppShell";
import { appNavigation } from "@/lib/navigation";
import { buildFinancePageView } from "@/lib/portfolio-view-model";
import { loadPortfolio } from "@/lib/server/portfolio-service";
import { FinancePageRenderer } from "@/src/components/finance/finance-page";
import { financePageSlugs } from "@/src/features/finance/registry";

type Props = {
  params: Promise<{
    slug: string[];
  }>;
};

export default async function CatchAllPage({ params }: Props) {
  const { slug } = await params;
  const pathname = `/${slug.join("/")}`;
  const item = appNavigation.flatMap((section) => section.items).find((entry) => entry.href === pathname);

  if (!item) {
    notFound();
  }

  const slugValue = slug.join("/");

  if (financePageSlugs.includes(slugValue as (typeof financePageSlugs)[number])) {
    const data = await loadPortfolio();
    const page = buildFinancePageView(
      slugValue as (typeof financePageSlugs)[number],
      data.snapshot,
      data.history,
    );

    return (
      <AppShell>
        <FinancePageRenderer page={page} />
      </AppShell>
    );
  }

  return (
    <AppShell>
      <section
        style={{
          display: "grid",
          gap: "18px",
          padding: "28px",
          border: "1px solid rgba(195, 207, 221, 0.64)",
          borderRadius: "24px",
          background: "rgba(255,255,255,0.88)",
          boxShadow: "var(--shadow-sm)",
        }}
      >
        <div>
          <p
            style={{
              margin: "0 0 10px",
              color: "var(--text-soft)",
              fontSize: "0.76rem",
              fontWeight: 700,
              letterSpacing: "0.16em",
              textTransform: "uppercase",
            }}
          >
            Coming Soon
          </p>
          <h2 style={{ margin: 0, fontSize: "2rem", fontWeight: 700, letterSpacing: "-0.04em" }}>{item.label}</h2>
          <p style={{ margin: "10px 0 0", color: "var(--text-muted)", lineHeight: 1.7 }}>
            이 화면은 Next 셸 마이그레이션의 다음 단계 대상입니다. 현재는 정보 구조와 내비게이션, 공통 레이아웃,
            반응형 동작을 먼저 고정해 둔 상태입니다.
          </p>
        </div>
      </section>
    </AppShell>
  );
}
