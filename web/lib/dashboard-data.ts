import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";

export const dashboardMetrics = [
  {
    label: "유동성 자산",
    value: "₩358M",
    caption: "즉시 활용 가능한 예적금과 현금성 자산",
    delta: "+12.4%",
    tone: "positive",
    icon: ArrowUpRight,
  },
  {
    label: "월 잉여금",
    value: "₩4.2M",
    caption: "고정비와 목표 납입 이후 남는 월 현금흐름",
    delta: "+0.8M",
    tone: "positive",
    icon: ArrowUpRight,
  },
  {
    label: "가중 평균 금리",
    value: "3.84%",
    caption: "대출 포트폴리오 평균 차입 비용",
    delta: "-0.3%p",
    tone: "positive",
    icon: ArrowDownRight,
  },
  {
    label: "변동성 노출",
    value: "24%",
    caption: "투자자산과 금리 민감 부채가 차지하는 비중",
    delta: "보합",
    tone: "neutral",
    icon: Minus,
  },
] as const;

export const priorities = [
  {
    tag: "Debt",
    window: "2주 내",
    title: "고금리 신용대출 우선 상환",
    description: "현금성 자산 일부를 고금리 잔액 상환으로 옮기면 월 이자 부담을 즉시 줄일 수 있습니다.",
  },
  {
    tag: "Goals",
    window: "이번 달",
    title: "주택 관련 목표 계정 분리",
    description: "단기 지출과 중기 목표 자금을 분리해 시뮬레이션 왜곡을 줄이는 구조가 필요합니다.",
  },
  {
    tag: "Investments",
    window: "분기 점검",
    title: "연금 비중 재조정",
    description: "세제 혜택 계정의 납입 여지가 남아 있어 장기 투자 계층 분리가 유효합니다.",
  },
] as const;

export const monthlyRunway = [
  { label: "고정 생활비", value: "₩2.6M", width: "62%" },
  { label: "대출 상환", value: "₩1.4M", width: "34%" },
  { label: "목표 납입", value: "₩1.1M", width: "26%" },
  { label: "자유 현금흐름", value: "₩4.2M", width: "100%" },
] as const;

export const projectionScenarios = [
  {
    label: "기준 시나리오",
    assumption: "투자 5.5% / 부동산 2.2% / 인플레이션 2.0%",
    value: "₩1.84B",
    delta: "+43%",
    tone: "positive",
  },
  {
    label: "보수 시나리오",
    assumption: "투자 3.2% / 부동산 0.8% / 인플레이션 2.4%",
    value: "₩1.59B",
    delta: "+24%",
    tone: "neutral",
  },
  {
    label: "긴축 시나리오",
    assumption: "투자 1.8% / 부동산 -0.5% / 인플레이션 3.0%",
    value: "₩1.42B",
    delta: "+11%",
    tone: "negative",
  },
] as const;
