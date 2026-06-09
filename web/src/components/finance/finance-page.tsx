type Align = "left" | "center" | "right";

export type FinanceMetric = {
  label: string;
  value: string;
  detail?: string;
  tone?: "default" | "positive" | "warning" | "danger";
};

export type FinanceColumn = {
  key: string;
  label: string;
  align?: Align;
};

export type FinanceRow = {
  id: string;
} & Record<string, string>;

export type FinanceHeroBadge = {
  label: string;
  tone?: "default" | "positive" | "warning";
};

export type FinanceCard = {
  eyebrow?: string;
  title: string;
  value: string;
  detail?: string;
  note?: string;
  chips?: string[];
  progress?: {
    label: string;
    value: number;
  };
};

export type FinanceChartPlaceholder = {
  title: string;
  description: string;
  tone?: "default" | "accent";
};

export type FinanceAssumption = {
  label: string;
  value: string;
  unit: string;
};

export type EditableSectionProps = {
  title: string;
  description?: string;
  addLabel: string;
  rowLabel: string;
  columns: FinanceColumn[];
  rows: FinanceRow[];
  summaryMetrics?: FinanceMetric[];
};

export type FinanceSection =
  | ({ kind: "editable" } & EditableSectionProps)
  | {
      kind: "cards";
      title: string;
      description?: string;
      cards: FinanceCard[];
      summaryMetrics?: FinanceMetric[];
    }
  | {
      kind: "metrics";
      title: string;
      description?: string;
      metrics: FinanceMetric[];
    }
  | {
      kind: "chart-grid";
      title: string;
      description?: string;
      charts: FinanceChartPlaceholder[];
      footnote?: string;
    }
  | {
      kind: "simulation-controls";
      title: string;
      description?: string;
      scenarios: string[];
      activeScenario: string;
      assumptions: FinanceAssumption[];
    };

export type FinancePage = {
  slug: string;
  eyebrow: string;
  title: string;
  description: string;
  badges?: FinanceHeroBadge[];
  heroMetrics?: FinanceMetric[];
  sections: FinanceSection[];
};

const styles = {
  stack: {
    display: "grid",
    gap: "24px",
  },
  panel: {
    border: "1px solid rgba(195, 207, 221, 0.64)",
    borderRadius: "24px",
    background: "rgba(255,255,255,0.9)",
    boxShadow: "0 8px 24px rgba(15, 23, 42, 0.06)",
  },
  sectionPanel: {
    border: "1px solid rgba(195, 207, 221, 0.64)",
    borderRadius: "20px",
    background: "rgba(255,255,255,0.92)",
    boxShadow: "0 8px 24px rgba(15, 23, 42, 0.05)",
    padding: "24px",
  },
  hero: {
    display: "grid",
    gap: "18px",
    padding: "28px",
  },
  eyebrow: {
    margin: "0 0 8px",
    color: "var(--text-soft)",
    fontSize: "0.76rem",
    fontWeight: 700,
    letterSpacing: "0.14em",
    textTransform: "uppercase" as const,
  },
  title: {
    margin: 0,
    fontSize: "clamp(1.9rem, 1.6rem + 1vw, 2.8rem)",
    fontWeight: 700,
    letterSpacing: "-0.04em",
    lineHeight: 1.05,
  },
  lead: {
    margin: 0,
    maxWidth: "62ch",
    color: "var(--text-muted)",
    lineHeight: 1.7,
  },
  badgeRow: {
    display: "flex",
    flexWrap: "wrap" as const,
    gap: "10px",
  },
  badge: {
    display: "inline-flex",
    alignItems: "center",
    minHeight: "36px",
    padding: "0 12px",
    borderRadius: "999px",
    fontSize: "0.85rem",
    fontWeight: 600,
    border: "1px solid rgba(37, 99, 235, 0.12)",
    background: "rgba(37, 99, 235, 0.08)",
    color: "var(--primary)",
  },
  sectionHeading: {
    margin: 0,
    fontSize: "1.1rem",
    fontWeight: 700,
    letterSpacing: "-0.02em",
  },
  sectionDescription: {
    margin: "8px 0 0",
    color: "var(--text-muted)",
    lineHeight: 1.6,
  },
  sectionHeaderRow: {
    display: "flex",
    flexWrap: "wrap" as const,
    justifyContent: "space-between",
    gap: "16px",
    alignItems: "flex-start",
  },
  primaryButton: {
    border: "1px solid rgba(37, 99, 235, 0.16)",
    background: "rgba(37, 99, 235, 0.08)",
    color: "var(--primary)",
    borderRadius: "999px",
    minHeight: "38px",
    padding: "0 14px",
    fontWeight: 600,
  },
  metricGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
    gap: "14px",
  },
  metricCard: {
    border: "1px solid rgba(217, 224, 234, 0.9)",
    borderRadius: "16px",
    background: "linear-gradient(180deg, rgba(248, 250, 252, 0.95) 0%, rgba(255,255,255,0.98) 100%)",
    padding: "18px",
  },
  metricLabel: {
    margin: "0 0 8px",
    color: "var(--text-soft)",
    fontSize: "0.76rem",
    fontWeight: 700,
    letterSpacing: "0.1em",
    textTransform: "uppercase" as const,
  },
  metricValue: {
    margin: 0,
    fontSize: "1.6rem",
    fontWeight: 700,
    letterSpacing: "-0.04em",
  },
  metricDetail: {
    margin: "8px 0 0",
    color: "var(--text-muted)",
    fontSize: "0.9rem",
    lineHeight: 1.5,
  },
  tableWrap: {
    overflowX: "auto" as const,
    border: "1px solid rgba(217, 224, 234, 0.9)",
    borderRadius: "16px",
  },
  table: {
    width: "100%",
    borderCollapse: "collapse" as const,
    minWidth: "720px",
  },
  th: {
    padding: "14px 16px",
    background: "rgba(248, 250, 252, 0.92)",
    color: "var(--text-soft)",
    fontSize: "0.78rem",
    fontWeight: 700,
    letterSpacing: "0.08em",
    textTransform: "uppercase" as const,
    borderBottom: "1px solid rgba(217, 224, 234, 0.9)",
  },
  td: {
    padding: "15px 16px",
    borderBottom: "1px solid rgba(235, 240, 246, 0.95)",
    color: "var(--text)",
    fontSize: "0.95rem",
  },
  tableNote: {
    margin: "12px 0 0",
    color: "var(--text-soft)",
    fontSize: "0.82rem",
  },
  cardGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(240px, 1fr))",
    gap: "14px",
  },
  cardItem: {
    border: "1px solid rgba(217, 224, 234, 0.92)",
    borderRadius: "18px",
    padding: "20px",
    background: "rgba(255,255,255,0.96)",
  },
  cardEyebrow: {
    margin: 0,
    color: "var(--primary)",
    fontSize: "0.78rem",
    fontWeight: 700,
    letterSpacing: "0.1em",
    textTransform: "uppercase" as const,
  },
  cardTitle: {
    margin: "8px 0 0",
    fontSize: "1.1rem",
    fontWeight: 700,
    letterSpacing: "-0.02em",
  },
  cardValue: {
    margin: "16px 0 0",
    fontSize: "1.8rem",
    fontWeight: 700,
    letterSpacing: "-0.04em",
  },
  cardDetail: {
    margin: "10px 0 0",
    color: "var(--text-muted)",
    lineHeight: 1.6,
  },
  chipRow: {
    display: "flex",
    flexWrap: "wrap" as const,
    gap: "8px",
    marginTop: "12px",
  },
  chip: {
    display: "inline-flex",
    minHeight: "28px",
    alignItems: "center",
    padding: "0 10px",
    borderRadius: "999px",
    background: "rgba(15, 23, 42, 0.06)",
    color: "var(--text-muted)",
    fontSize: "0.8rem",
    fontWeight: 600,
  },
  progressTrack: {
    width: "100%",
    height: "6px",
    borderRadius: "999px",
    background: "rgba(217, 224, 234, 0.92)",
    overflow: "hidden" as const,
    marginTop: "14px",
  },
  progressFill: {
    height: "100%",
    borderRadius: "999px",
    background: "var(--primary)",
  },
  chartGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(260px, 1fr))",
    gap: "14px",
  },
  chartCard: {
    minHeight: "220px",
    border: "1px dashed rgba(37, 99, 235, 0.28)",
    borderRadius: "18px",
    padding: "18px",
    background: "linear-gradient(180deg, rgba(248, 250, 252, 0.92) 0%, rgba(255,255,255,0.98) 100%)",
    display: "grid",
    alignContent: "space-between",
    gap: "14px",
  },
  chartPlaceholder: {
    minHeight: "120px",
    borderRadius: "14px",
    background:
      "linear-gradient(180deg, rgba(37, 99, 235, 0.08) 0%, rgba(37, 99, 235, 0.02) 100%)",
    display: "grid",
    placeItems: "center",
    color: "var(--text-soft)",
    fontSize: "0.9rem",
    fontWeight: 600,
  },
  scenarioGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(120px, 1fr))",
    gap: "10px",
  },
  scenarioButton: {
    minHeight: "42px",
    borderRadius: "12px",
    border: "1px solid rgba(217, 224, 234, 0.92)",
    background: "rgba(248, 250, 252, 0.92)",
    fontWeight: 600,
    color: "var(--text-muted)",
  },
  assumptionGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(160px, 1fr))",
    gap: "12px",
  },
  assumptionCard: {
    border: "1px solid rgba(217, 224, 234, 0.9)",
    borderRadius: "16px",
    padding: "16px",
    background: "rgba(255,255,255,0.96)",
  },
  assumptionValue: {
    margin: "10px 0 0",
    fontSize: "1.3rem",
    fontWeight: 700,
    letterSpacing: "-0.03em",
  },
} satisfies Record<string, React.CSSProperties>;

function toneColor(tone: FinanceMetric["tone"]) {
  if (tone === "positive") return "var(--success)";
  if (tone === "warning") return "var(--warning)";
  if (tone === "danger") return "var(--danger)";
  return "var(--text)";
}

function badgeStyle(tone?: FinanceHeroBadge["tone"]): React.CSSProperties {
  if (tone === "positive") {
    return { ...styles.badge, color: "var(--success)", background: "rgba(15, 159, 110, 0.1)", borderColor: "rgba(15, 159, 110, 0.16)" };
  }

  if (tone === "warning") {
    return { ...styles.badge, color: "var(--warning)", background: "rgba(217, 119, 6, 0.1)", borderColor: "rgba(217, 119, 6, 0.16)" };
  }

  return styles.badge;
}

function alignStyle(align?: Align): React.CSSProperties {
  return { textAlign: align ?? "left" };
}

export function FinanceMetricGrid({ metrics }: { metrics: FinanceMetric[] }) {
  return (
    <div style={styles.metricGrid}>
      {metrics.map((metric) => (
        <article key={`${metric.label}-${metric.value}`} style={styles.metricCard}>
          <p style={styles.metricLabel}>{metric.label}</p>
          <p style={{ ...styles.metricValue, color: toneColor(metric.tone) }}>{metric.value}</p>
          {metric.detail ? <p style={styles.metricDetail}>{metric.detail}</p> : null}
        </article>
      ))}
    </div>
  );
}

export function EditableSection({
  title,
  description,
  addLabel,
  rowLabel,
  columns,
  rows,
  summaryMetrics,
}: EditableSectionProps) {
  return (
    <section style={styles.sectionPanel}>
      <div style={styles.sectionHeaderRow}>
        <div>
          <h2 style={styles.sectionHeading}>{title}</h2>
          {description ? <p style={styles.sectionDescription}>{description}</p> : null}
        </div>
        <button type="button" style={styles.primaryButton}>
          {addLabel}
        </button>
      </div>

      <div style={{ ...styles.tableWrap, marginTop: "18px" }}>
        <table style={styles.table}>
          <caption style={{ position: "absolute", width: 1, height: 1, padding: 0, margin: -1, overflow: "hidden", clip: "rect(0,0,0,0)", whiteSpace: "nowrap", border: 0 }}>
            {rowLabel} 데모 편집 표
          </caption>
          <thead>
            <tr>
              {columns.map((column) => (
                <th key={column.key} style={{ ...styles.th, ...alignStyle(column.align) }}>
                  {column.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id}>
                {columns.map((column) => (
                  <td key={`${row.id}-${column.key}`} style={{ ...styles.td, ...alignStyle(column.align) }}>
                    {row[column.key] ?? "—"}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p style={styles.tableNote}>실데이터 연결 전까지는 샘플 구조로 편집 흐름만 검증합니다.</p>
      {summaryMetrics?.length ? (
        <div style={{ marginTop: "18px" }}>
          <FinanceMetricGrid metrics={summaryMetrics} />
        </div>
      ) : null}
    </section>
  );
}

function CardSection({
  title,
  description,
  cards,
  summaryMetrics,
}: Extract<FinanceSection, { kind: "cards" }>) {
  return (
    <section style={styles.sectionPanel}>
      <h2 style={styles.sectionHeading}>{title}</h2>
      {description ? <p style={styles.sectionDescription}>{description}</p> : null}
      <div style={{ ...styles.cardGrid, marginTop: "18px" }}>
        {cards.map((card) => (
          <article key={`${card.title}-${card.value}`} style={styles.cardItem}>
            {card.eyebrow ? <p style={styles.cardEyebrow}>{card.eyebrow}</p> : null}
            <h3 style={styles.cardTitle}>{card.title}</h3>
            <p style={styles.cardValue}>{card.value}</p>
            {card.detail ? <p style={styles.cardDetail}>{card.detail}</p> : null}
            {card.progress ? (
              <>
                <div style={styles.progressTrack} aria-label={card.progress.label} role="progressbar" aria-valuenow={card.progress.value} aria-valuemin={0} aria-valuemax={100}>
                  <div style={{ ...styles.progressFill, width: `${Math.max(0, Math.min(100, card.progress.value))}%` }} />
                </div>
                <p style={styles.tableNote}>{card.progress.label}</p>
              </>
            ) : null}
            {card.chips?.length ? (
              <div style={styles.chipRow}>
                {card.chips.map((chip) => (
                  <span key={chip} style={styles.chip}>
                    {chip}
                  </span>
                ))}
              </div>
            ) : null}
            {card.note ? <p style={styles.tableNote}>{card.note}</p> : null}
          </article>
        ))}
      </div>
      {summaryMetrics?.length ? (
        <div style={{ marginTop: "18px" }}>
          <FinanceMetricGrid metrics={summaryMetrics} />
        </div>
      ) : null}
    </section>
  );
}

function MetricsSection({ title, description, metrics }: Extract<FinanceSection, { kind: "metrics" }>) {
  return (
    <section style={styles.sectionPanel}>
      <h2 style={styles.sectionHeading}>{title}</h2>
      {description ? <p style={styles.sectionDescription}>{description}</p> : null}
      <div style={{ marginTop: "18px" }}>
        <FinanceMetricGrid metrics={metrics} />
      </div>
    </section>
  );
}

function ChartGridSection({ title, description, charts, footnote }: Extract<FinanceSection, { kind: "chart-grid" }>) {
  return (
    <section style={styles.sectionPanel}>
      <h2 style={styles.sectionHeading}>{title}</h2>
      {description ? <p style={styles.sectionDescription}>{description}</p> : null}
      <div style={{ ...styles.chartGrid, marginTop: "18px" }}>
        {charts.map((chart) => (
          <article key={chart.title} style={styles.chartCard}>
            <div>
              <h3 style={{ ...styles.cardTitle, marginTop: 0 }}>{chart.title}</h3>
              <p style={styles.cardDetail}>{chart.description}</p>
            </div>
            <div style={styles.chartPlaceholder}>차트 연결 예정</div>
          </article>
        ))}
      </div>
      {footnote ? <p style={{ ...styles.tableNote, marginTop: "14px" }}>{footnote}</p> : null}
    </section>
  );
}

function SimulationControlsSection({
  title,
  description,
  scenarios,
  activeScenario,
  assumptions,
}: Extract<FinanceSection, { kind: "simulation-controls" }>) {
  return (
    <section style={styles.sectionPanel}>
      <h2 style={styles.sectionHeading}>{title}</h2>
      {description ? <p style={styles.sectionDescription}>{description}</p> : null}
      <div style={{ ...styles.scenarioGrid, marginTop: "18px" }}>
        {scenarios.map((scenario) => (
          <button
            key={scenario}
            type="button"
            style={
              scenario === activeScenario
                ? { ...styles.scenarioButton, color: "var(--primary)", borderColor: "rgba(37, 99, 235, 0.36)", background: "rgba(37, 99, 235, 0.08)" }
                : styles.scenarioButton
            }
          >
            {scenario}
          </button>
        ))}
      </div>
      <div style={{ ...styles.assumptionGrid, marginTop: "18px" }}>
        {assumptions.map((assumption) => (
          <article key={assumption.label} style={styles.assumptionCard}>
            <p style={styles.metricLabel}>{assumption.label}</p>
            <p style={styles.assumptionValue}>
              {assumption.value}
              <span style={{ color: "var(--text-muted)", fontSize: "0.95rem", marginLeft: "4px" }}>{assumption.unit}</span>
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}

function renderSection(section: FinanceSection) {
  switch (section.kind) {
    case "editable":
      return <EditableSection key={section.title} {...section} />;
    case "cards":
      return <CardSection key={section.title} {...section} />;
    case "metrics":
      return <MetricsSection key={section.title} {...section} />;
    case "chart-grid":
      return <ChartGridSection key={section.title} {...section} />;
    case "simulation-controls":
      return <SimulationControlsSection key={section.title} {...section} />;
    default:
      return null;
  }
}

export function FinancePageRenderer({ page }: { page: FinancePage }) {
  return (
    <div style={styles.stack}>
      <section style={{ ...styles.panel, ...styles.hero }}>
        <div>
          <p style={styles.eyebrow}>{page.eyebrow}</p>
          <h1 style={styles.title}>{page.title}</h1>
          <p style={{ ...styles.lead, marginTop: "14px" }}>{page.description}</p>
        </div>
        {page.badges?.length ? (
          <div style={styles.badgeRow}>
            {page.badges.map((badge) => (
              <span key={badge.label} style={badgeStyle(badge.tone)}>
                {badge.label}
              </span>
            ))}
          </div>
        ) : null}
        {page.heroMetrics?.length ? <FinanceMetricGrid metrics={page.heroMetrics} /> : null}
      </section>
      {page.sections.map(renderSection)}
    </div>
  );
}
