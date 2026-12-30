"use client";

import { useState } from "react";
import { isSignedOut, type Kingdom } from "../api/client";
import { BattleInvite } from "../features/battle/BattleInvite";
import { AcademyPanel } from "../features/academy/AcademyPanel";
import { ChallengePanel } from "../features/academy/ChallengePanel";
import { KingdomPanel } from "../features/kingdom/KingdomPanel";
import { useKingdom } from "../features/kingdom/useKingdom";
import { SkillPanel } from "../features/skills/SkillPanel";
import { ReviewPanel } from "../features/reviews/ReviewPanel";
import { AccountBar } from "../features/session/AccountBar";
import { StartPanel } from "../features/session/StartPanel";
import { BattlePanel } from "./BattlePanel";
import { TEXT } from "./constants";

export function GameScreen() {
  const kingdom = useKingdom();

  if (isSignedOut(kingdom.error)) return <StartPanel />;
  if (kingdom.data) return <Game kingdom={kingdom.data} loadedAt={kingdom.dataUpdatedAt} />;
  if (kingdom.error) return <p role="alert">{kingdom.error.message}</p>;
  return <p>{TEXT.loading}</p>;
}

type Activity = "academy" | "challenge" | "battle";

function Game({ kingdom, loadedAt }: { kingdom: Kingdom; loadedAt: number }) {
  const [activity, setActivity] = useState<Activity>("academy");
  const townHall = kingdom.buildings.find(({ name }) => name === "town_hall");
  const backToAcademy = () => setActivity("academy");

  return (
    <>
      <AccountBar />
      <div className="layout">
        <KingdomPanel
          kingdom={kingdom}
          loadedAt={loadedAt}
          onChallenge={() => setActivity("challenge")}
        />
        {activity === "challenge" && townHall && (
          <ChallengePanel townHallLevel={townHall.level} onLeave={backToAcademy} />
        )}
        {activity === "battle" && <BattlePanel onLeave={backToAcademy} />}
        {activity === "academy" && (
          <>
            <AcademyPanel />
            <BattleInvite onEnter={() => setActivity("battle")} />
          </>
        )}
        <ReviewPanel />
        <SkillPanel knowledgePoints={kingdom.knowledge_points} />
      </div>
    </>
  );
}
