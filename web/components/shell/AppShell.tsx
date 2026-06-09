"use client";

import { useMemo, useState } from "react";
import { Bell, Menu, Search } from "lucide-react";
import { usePathname } from "next/navigation";

import { appNavigation } from "@/lib/navigation";

import styles from "./app-shell.module.css";
import { MobileDrawer } from "./MobileDrawer";
import { Sidebar } from "./Sidebar";
import { cn } from "@/lib/utils";

type AppShellProps = {
  children: React.ReactNode;
};

export function AppShell({ children }: AppShellProps) {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const pathname = usePathname();

  const currentItem = useMemo(
    () => appNavigation.flatMap((section) => section.items).find((item) => item.href === pathname),
    [pathname],
  );

  return (
    <div className={styles.shell}>
      <div className={styles.frame}>
        <aside className={styles.sidebar}>
          <Sidebar currentPath={pathname} />
        </aside>
        <div className={styles.main}>
          <header className={styles.topbar}>
            <div className={styles.topbarLeft}>
              <button
                type="button"
                className={styles.menuButton}
                onClick={() => setDrawerOpen(true)}
                aria-label="Open navigation"
              >
                <Menu size={18} />
              </button>
              <div>
                <p className={styles.eyebrow}>Private Wealth OS</p>
                <h1 className={styles.pageTitle}>{currentItem?.label ?? "자산현황"}</h1>
                <p className={styles.pageLead}>
                  현금흐름, 순자산, 리스크를 같은 운영 화면에서 다룹니다.
                </p>
              </div>
            </div>
            <div className={styles.topbarRight}>
              <div className={styles.status}>
                <span className={styles.statusDot} aria-hidden="true" />
                데이터 동기화 정상
              </div>
              <button type="button" className={styles.ghostButton}>
                <Search size={16} />
                빠른 찾기
              </button>
              <button type="button" className={styles.ghostButton} aria-label="Notifications">
                <Bell size={16} />
              </button>
              <button type="button" className={cn(styles.pillButton)}>
                저장 준비
              </button>
            </div>
          </header>
          <main className={styles.content}>{children}</main>
        </div>
      </div>
      <MobileDrawer open={drawerOpen} onClose={() => setDrawerOpen(false)} currentPath={pathname} />
    </div>
  );
}
