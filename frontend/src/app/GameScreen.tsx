"use client";

import { isSignedOut } from "../api/client";
import { AcademyPanel } from "../features/academy/AcademyPanel";
import { KingdomPanel } from "../features/kingdom/KingdomPanel";
import { useKingdom } from "../features/kingdom/useKingdom";
import { SkillPanel } from "../features/skills/SkillPanel";
import { AccountBar } from "../features/session/AccountBar";
import { StartPanel } from "../features/session/StartPanel";

export function GameScreen() {
  const kingdom = useKingdom();

  if (isSignedOut(kingdom.error)) return <StartPanel />;
  if (kingdom.data) {
    return (
      <>
        <AccountBar />
        <div className="layout">
          <KingdomPanel kingdom={kingdom.data} loadedAt={kingdom.dataUpdatedAt} />
          <AcademyPanel />
          <SkillPanel knowledgePoints={kingdom.data.knowledge_points} />
        </div>
      </>
    );
  }
  if (kingdom.error) return <p role="alert">{kingdom.error.message}</p>;
  return <p>Đang tải thành trì…</p>;
}
