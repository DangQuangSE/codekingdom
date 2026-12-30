"use client";

import { useState } from "react";
import { isSignedOut, type Kingdom } from "../api/client";
import { AcademyPanel } from "../features/academy/AcademyPanel";
import { ChallengePanel } from "../features/academy/ChallengePanel";
import { KingdomPanel } from "../features/kingdom/KingdomPanel";
import { useKingdom } from "../features/kingdom/useKingdom";
import { SkillPanel } from "../features/skills/SkillPanel";
import { ReviewPanel } from "../features/reviews/ReviewPanel";
import { AccountBar } from "../features/session/AccountBar";
import { StartPanel } from "../features/session/StartPanel";
import { TEXT } from "./constants";

export function GameScreen() {
  const kingdom = useKingdom();

  if (isSignedOut(kingdom.error)) return <StartPanel />;
  if (kingdom.data) return <Game kingdom={kingdom.data} loadedAt={kingdom.dataUpdatedAt} />;
  if (kingdom.error) return <p role="alert">{kingdom.error.message}</p>;
  return <p>{TEXT.loading}</p>;
}

function Game({ kingdom, loadedAt }: { kingdom: Kingdom; loadedAt: number }) {
  const [isChallenging, setIsChallenging] = useState(false);
  const townHall = kingdom.buildings.find(({ name }) => name === "town_hall");

  return (
    <>
      <AccountBar />
      <div className="layout">
        <KingdomPanel
          kingdom={kingdom}
          loadedAt={loadedAt}
          onChallenge={() => setIsChallenging(true)}
        />
        {isChallenging && townHall ? (
          <ChallengePanel townHallLevel={townHall.level} onLeave={() => setIsChallenging(false)} />
        ) : (
          <AcademyPanel />
        )}
        <ReviewPanel />
        <SkillPanel knowledgePoints={kingdom.knowledge_points} />
      </div>
    </>
  );
}
