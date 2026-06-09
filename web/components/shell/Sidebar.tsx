import Link from "next/link";
import { ArrowRight } from "lucide-react";

import { appNavigation } from "@/lib/navigation";

import styles from "./app-shell.module.css";
import { NavSection } from "./nav-section";

type SidebarProps = {
  currentPath: string;
  hideBrand?: boolean;
  hideFooter?: boolean;
};

export function Sidebar({ currentPath, hideBrand = false, hideFooter = false }: SidebarProps) {
  return (
    <div className={styles.sidebarInner}>
      {!hideBrand ? (
        <div>
          <div className={styles.brand}>
            <div className={styles.brandMark}>M</div>
            <div>
              <p className={styles.brandTitle}>My Asset</p>
              <p className={styles.brandSubtitle}>Private Wealth OS</p>
            </div>
          </div>
        </div>
      ) : null}

      <nav className={styles.nav} aria-label="Primary">
        {appNavigation.map((section) => (
          <NavSection key={section.title} section={section} currentPath={currentPath} />
        ))}
      </nav>

      {!hideFooter ? (
        <div className={styles.sidebarFooter}>
          <div>
            <p className={styles.sidebarFooterTitle}>이번 주 운영 포인트</p>
            <p className={styles.sidebarFooterText}>
              저축률, 부채 상환 압력, 목표별 자금 배분을 같은 기준으로 보도록 설계된 셸입니다.
            </p>
          </div>
          <Link href="/" className={styles.navLink}>
            <span className={styles.navLabel}>대시보드 열기</span>
            <ArrowRight size={16} />
          </Link>
        </div>
      ) : null}
    </div>
  );
}
