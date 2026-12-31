"use client";

import type { ReactNode } from "react";
import { isSignedOut } from "../api/client";
import { ResourceBar } from "../features/kingdom/ResourceBar";
import { useKingdom } from "../features/kingdom/useKingdom";
import { AccountMenu } from "../features/session/AccountMenu";
import { TEXT } from "./constants";
import { Dock } from "./Dock";
import styles from "./GameShell.module.css";
import { TitleScreen } from "./TitleScreen";

/** Khung chung của mọi màn hình: tài nguyên ở trên, thanh chuyển màn ở dưới. */
export function GameShell({ children }: { children: ReactNode }) {
  const kingdom = useKingdom();

  if (isSignedOut(kingdom.error)) return <TitleScreen />;
  if (!kingdom.data) {
    return (
      <main className={styles.waiting}>
        {kingdom.error ? <p role="alert">{kingdom.error.message}</p> : <p>{TEXT.loading}</p>}
      </main>
    );
  }
  return (
    <div className={styles.shell}>
      <header className={styles.top}>
        <h1 className={styles.logo}>{TEXT.title}</h1>
        <ResourceBar kingdom={kingdom.data} loadedAt={kingdom.dataUpdatedAt} />
        <AccountMenu />
      </header>
      <main className={styles.stage}>{children}</main>
      <Dock />
    </div>
  );
}
