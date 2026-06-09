import {
  ArrowLeftRight,
  Building2,
  CreditCard,
  Gem,
  HandCoins,
  Landmark,
  LayoutDashboard,
  LineChart,
  PiggyBank,
  Target,
  WalletCards,
} from "lucide-react";

import type { LucideIcon } from "lucide-react";

export type NavItem = {
  label: string;
  href: string;
  icon: LucideIcon;
};

export type NavSection = {
  title: string;
  items: NavItem[];
};

export const appNavigation: NavSection[] = [
  {
    title: "종합",
    items: [{ label: "자산현황", href: "/", icon: LayoutDashboard }],
  },
  {
    title: "자산 · 부채",
    items: [
      { label: "예적금", href: "/savings", icon: PiggyBank },
      { label: "부동산", href: "/real-estate", icon: Building2 },
      { label: "투자자산", href: "/investments", icon: LineChart },
      { label: "연금자산", href: "/pension", icon: Landmark },
      { label: "대출 / 부채", href: "/loans", icon: CreditCard },
    ],
  },
  {
    title: "현금흐름 · 계획",
    items: [
      { label: "월별 현금흐름", href: "/cashflow", icon: ArrowLeftRight },
      { label: "자산 시뮬레이션", href: "/simulation", icon: Gem },
      { label: "목표관리", href: "/goals", icon: Target },
    ],
  },
  {
    title: "이력",
    items: [{ label: "연도별 이력", href: "/history", icon: WalletCards }],
  },
  {
    title: "지원",
    items: [{ label: "어시스턴트", href: "/assistant", icon: HandCoins }],
  },
];
