import { ArrowDownRight, ArrowUpRight, Minus, ShieldAlert, Target, Wallet } from "lucide-react";

import type { DashboardMetricItem, DashboardViewModel } from "@/lib/portfolio-view-model";

import styles from "./dashboard.module.css";

type DashboardPageProps = {
  model: DashboardViewModel;
};

const metricIcons = {
  up: ArrowUpRight,
  down: ArrowDownRight,
  flat: Minus,
} as const;

export function DashboardPage({ model }: DashboardPageProps) {
  const debtRatioNumber = Number.parseFloat(model.debtRatioValue);

  return (
    <div className={styles.stack}>
      <section className={styles.hero}>
        <div className={`${styles.panel} ${styles.heroPanel}`}>
          <p className={styles.eyebrow}>Personal Finance OS</p>
          <p className={styles.identityLabel}>개인 자산 운영 보드</p>
          <h2 className={styles.heroTitle}>{model.heroValue}</h2>
          <p className={styles.heroSummary}>
            순자산, 현금흐름, 부채를 한 화면에서 보고 다음 재무 행동을 결정합니다.
          </p>
          <p className={styles.heroLead}>{model.heroLead}</p>

          <div className={styles.heroMetaRow}>
            {model.heroMeta.map((item) => (
              <div key={item} className={styles.chip}>
                <Wallet size={16} />
                {item}
              </div>
            ))}
          </div>

          <div className={styles.heroHighlights}>
            {model.heroMetrics.map((metric) => (
              <div key={metric.label} className={styles.highlight}>
                <p className={styles.kpiLabel}>{metric.label}</p>
                <p className={styles.kpiValue}>{metric.value}</p>
                <p className={styles.kpiCaption}>{metric.detail}</p>
              </div>
            ))}
          </div>
        </div>

        <aside className={`${styles.panel} ${styles.heroAside}`}>
          <div>
            <p className={styles.eyebrow}>첫 확인 지표</p>
            <div className={styles.ringWrap}>
              <div
                className={styles.ring}
                style={{
                  background: `radial-gradient(closest-side, white 69%, transparent 70% 100%), conic-gradient(var(--primary) 0 ${Math.min(
                    100,
                    Math.max(0, debtRatioNumber),
                  )}%, rgba(217, 224, 234, 0.9) ${Math.min(100, Math.max(0, debtRatioNumber))}% 100%)`,
                }}
              >
                <div className={styles.ringLabel}>
                  <p className={styles.ringValue}>{model.debtRatioValue}</p>
                  <p className={styles.ringText}>{model.debtRatioLabel}</p>
                </div>
              </div>
            </div>
          </div>
          <div className={styles.priorityItem}>
            <div className={styles.priorityMeta}>
              <span>Liquidity</span>
              <span>{model.liquidityText}</span>
            </div>
            <p className={styles.tightText}>
              유동성 여력과 부채 압력을 동시에 읽도록 첫 화면에 같은 비중으로 배치했습니다.
            </p>
          </div>
        </aside>
      </section>

      <section className={styles.block}>
        <div className={styles.blockHeader}>
          <h3 className={styles.blockTitle}>현재 상태</h3>
          <p className={styles.blockLead}>지금 얼마를 가지고 있고, 매달 얼마가 남는지 먼저 봅니다.</p>
        </div>
      </section>

      <section className={styles.metricGrid}>
        {model.dashboardMetrics.map((metric) => {
          const Icon = metricIcons[metric.icon];

          return (
            <article key={metric.label} className={`${styles.panel} ${styles.metricCard}`}>
              <div className={styles.metricRow}>
                <div>
                  <p className={styles.kpiLabel}>{metric.label}</p>
                  <p className={styles.kpiValue}>{metric.value}</p>
                  <p className={styles.kpiCaption}>{metric.caption}</p>
                </div>
                <div className={`${styles.metricDelta} ${styles[metric.tone]}`}>
                  <Icon size={14} />
                  {metric.delta}
                </div>
              </div>
            </article>
          );
        })}
      </section>

      <section className={styles.sectionGrid}>
        <article className={`${styles.panel} ${styles.heroAside}`}>
          <div className={styles.cardHeader}>
            <div>
              <h3 className={styles.cardTitle}>문제 신호</h3>
              <p className={styles.cardLead}>지금 구조에서 먼저 점검해야 할 위험 요소입니다.</p>
            </div>
          </div>
          <div className={styles.priorityList}>
            {model.problemSignals.map((signal) => (
              <div key={signal.title} className={styles.priorityItem}>
                <div className={styles.priorityMeta}>
                  <span>{signal.severity === "high" ? "High" : signal.severity === "medium" ? "Medium" : "Low"}</span>
                  <span>점검 필요</span>
                </div>
                <strong>{signal.title}</strong>
                <p className={`${styles.tightText} ${styles.muted}`}>{signal.detail}</p>
              </div>
            ))}
          </div>
        </article>

        <article className={`${styles.panel} ${styles.heroAside}`}>
          <div className={styles.cardHeader}>
            <div>
              <h3 className={styles.cardTitle}>지금 할 일</h3>
              <p className={styles.cardLead}>현재 데이터에서 바로 도출한 우선 행동입니다.</p>
            </div>
            <ShieldAlert size={18} color="var(--warning)" />
          </div>
          <div className={styles.priorityList}>
            {model.recommendedActions.map((item) => (
              <div key={item.title} className={styles.priorityItem}>
                <div className={styles.priorityMeta}>
                  <span>{item.priority === "primary" ? "우선" : "다음"}</span>
                  <span>{item.priority === "primary" ? "이번 달 최우선" : "보조 액션"}</span>
                </div>
                <strong>{item.title}</strong>
                <p className={`${styles.tightText} ${styles.muted}`}>{item.detail}</p>
              </div>
            ))}
          </div>
        </article>

        <article className={`${styles.panel} ${styles.heroPanel}`}>
          <div className={styles.cardHeader}>
            <div>
              <h3 className={styles.cardTitle}>판단 근거</h3>
              <p className={styles.cardLead}>왜 이런 판단이 나왔는지 자산 배분과 부채 압력으로 설명합니다.</p>
            </div>
            <div className={styles.chip}>실데이터 기반</div>
          </div>

          <div className={styles.allocationChart}>
            <div className={styles.allocationBar} aria-hidden="true">
              {model.allocation.map((item) => (
                <div
                  key={item.label}
                  style={{
                    width: item.value,
                    background: item.color,
                  }}
                />
              ))}
            </div>
            <div className={styles.allocationLegend}>
              {model.allocation.map((item) => (
                <LegendRow
                  key={item.label}
                  color={item.color}
                  label={item.label}
                  value={item.value}
                  amount={item.amount}
                />
              ))}
            </div>
          </div>
        </article>
      </section>

      <section className={styles.flowGrid}>
        <article className={`${styles.panel} ${styles.heroPanel}`}>
          <div className={styles.cardHeader}>
            <div>
              <h3 className={styles.cardTitle}>월별 자금 여력</h3>
              <p className={styles.cardLead}>현금흐름 스냅샷에서 바로 계산한 막대 요약입니다.</p>
            </div>
            <div className={styles.chip}>
              <Target size={16} />
              운영 관측치
            </div>
          </div>

          <div className={styles.flowBars}>
            {model.monthlyRunway.map((row) => (
              <div key={row.label} className={styles.flowRow}>
                <div className={styles.flowRowMeta}>
                  <span>{row.label}</span>
                  <span>{row.value}</span>
                </div>
                <div className={styles.flowTrack}>
                  <div className={styles.flowFill} style={{ width: row.width }} />
                </div>
              </div>
            ))}
          </div>
        </article>

        <article className={`${styles.panel} ${styles.heroPanel}`}>
          <div className={styles.cardHeader}>
            <div>
              <h3 className={styles.cardTitle}>미래 검토</h3>
              <p className={styles.cardLead}>저장된 가정값에서 계산한 시나리오 비교입니다.</p>
            </div>
          </div>

          <div className={styles.scenarioTable}>
            {model.projectionScenarios.map((scenario) => (
              <div key={scenario.label} className={styles.scenarioRow}>
                <div>
                  <strong>{scenario.label}</strong>
                  <p className={`${styles.tightText} ${styles.muted}`}>{scenario.assumption}</p>
                </div>
                <strong>{scenario.value}</strong>
                <span className={`${styles.metricDelta} ${styles[scenario.tone]}`}>{scenario.delta}</span>
              </div>
            ))}
          </div>
        </article>
      </section>
    </div>
  );
}

function LegendRow({
  color,
  label,
  amount,
  value,
}: {
  color: string;
  label: string;
  amount: string;
  value: string;
}) {
  return (
    <div className={styles.legendRow}>
      <span className={styles.legendSwatch} style={{ background: color }} aria-hidden="true" />
      <p className={styles.tightText}>{label}</p>
      <p className={`${styles.tightText} ${styles.muted}`}>{amount}</p>
      <strong>{value}</strong>
    </div>
  );
}
