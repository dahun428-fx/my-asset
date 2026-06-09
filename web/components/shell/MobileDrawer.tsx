"use client";

import { useEffect } from "react";
import { X } from "lucide-react";

import styles from "./app-shell.module.css";
import { Sidebar } from "./Sidebar";

type MobileDrawerProps = {
  open: boolean;
  onClose: () => void;
  currentPath: string;
};

export function MobileDrawer({ open, onClose, currentPath }: MobileDrawerProps) {
  useEffect(() => {
    if (!open) {
      return undefined;
    }

    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [open, onClose]);

  useEffect(() => {
    if (!open) {
      document.body.style.removeProperty("overflow");
      return undefined;
    }

    document.body.style.setProperty("overflow", "hidden");
    return () => {
      document.body.style.removeProperty("overflow");
    };
  }, [open]);

  if (!open) {
    return null;
  }

  return (
    <>
      <button
        type="button"
        className={styles.drawerBackdrop}
        onClick={onClose}
        aria-label="Close navigation"
      />
      <div
        className={styles.drawerPanel}
        role="dialog"
        aria-modal="true"
        aria-label="Navigation"
      >
        <div className={styles.drawerHeader}>
          <div>
            <p className={styles.brandTitle}>My Asset</p>
            <p className={styles.brandSubtitle}>Private Wealth OS</p>
          </div>
          <button type="button" className={styles.closeButton} onClick={onClose} aria-label="Close navigation">
            <X size={18} />
          </button>
        </div>
        <Sidebar currentPath={currentPath} hideBrand hideFooter />
      </div>
    </>
  );
}
