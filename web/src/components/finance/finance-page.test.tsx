import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { EditableSection, FinancePageRenderer } from "./finance-page";
import { getFinancePage } from "../../features/finance/registry";

describe("FinancePage components", () => {
  it("renders headers, rows, add action, and summary metrics", () => {
    const markup = renderToStaticMarkup(
      <EditableSection
        title="보유 상품"
        description="예적금 상품을 직접 편집합니다."
        addLabel="+ 예적금 추가"
        rowLabel="예적금"
        columns={[
          { key: "type", label: "구분" },
          { key: "institution", label: "금융기관" },
          { key: "amount", label: "예치금액(₩)", align: "right" },
        ]}
        rows={[
          { id: "s-1", type: "정기예금", institution: "카카오뱅크", amount: "₩80,000,000" },
          { id: "s-2", type: "CMA", institution: "한국투자", amount: "₩12,000,000" },
        ]}
        summaryMetrics={[
          { label: "총 예치금액", value: "₩92,000,000", detail: "2개 상품" },
          { label: "월 이자수입", value: "₩218,000", detail: "세전 추정" },
        ]}
      />,
    );

    expect(markup).toMatch(/보유 상품/);
    expect(markup).toMatch(/\+ 예적금 추가/);
    expect(markup).toMatch(/예치금액\(₩\)/);
    expect(markup).toMatch(/카카오뱅크/);
    expect(markup).toMatch(/총 예치금액/);
    expect(markup).toMatch(/데모 편집 표/);
  });

  it("renders simulation controls and placeholder chart content", () => {
    const markup = renderToStaticMarkup(<FinancePageRenderer page={getFinancePage("simulation")} />);

    expect(markup).toMatch(/자산 성장 시뮬레이션/);
    expect(markup).toMatch(/보수/);
    expect(markup).toMatch(/사용자 정의/);
    expect(markup).toMatch(/예적금 수익률/);
    expect(markup).toMatch(/연도별 자산 추이/);
    expect(markup).toMatch(/차트 연결 예정/);
  });
});
