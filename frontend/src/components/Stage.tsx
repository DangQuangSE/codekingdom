import type { ReactNode } from "react";
import styles from "./Stage.module.css";

/** Màn hình rộng: cảnh bên trái, nội dung cuộn riêng bên phải. Màn hình hẹp: cảnh ở trên. */
export function Stage({ scene, children }: { scene: ReactNode; children: ReactNode }) {
  return (
    <div className={styles.stage}>
      {scene}
      <div className={styles.content}>
        <section className="desk panel">{children}</section>
      </div>
    </div>
  );
}
