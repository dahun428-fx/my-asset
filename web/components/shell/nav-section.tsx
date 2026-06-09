import Link from "next/link";

import type { NavSection as NavSectionType } from "@/lib/navigation";

import styles from "./app-shell.module.css";

type Props = {
  section: NavSectionType;
  currentPath: string;
};

export function NavSection({ section, currentPath }: Props) {
  return (
    <section>
      <p className={styles.navSectionTitle}>{section.title}</p>
      <div className={styles.navList}>
        {section.items.map((item) => {
          const Icon = item.icon;
          const isActive = item.href === currentPath;

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`${styles.navLink} ${isActive ? styles.navLinkActive : ""}`}
              aria-current={isActive ? "page" : undefined}
            >
              <Icon size={18} aria-hidden="true" />
              <span className={styles.navLabel}>{item.label}</span>
            </Link>
          );
        })}
      </div>
    </section>
  );
}
