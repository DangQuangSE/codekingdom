import type { Building } from "../../api/client";
import { TEXT } from "./constants";

export type UpgradeState =
  | { status: "ready"; label: string }
  | { status: "blocked"; label: string };

type Input = { building: Building; gold: number; hasOpenChallenge: boolean };

export function upgradeState({ building, gold, hasOpenChallenge }: Input): UpgradeState {
  const isTownHall = building.name === "town_hall";
  if (hasOpenChallenge) {
    return isTownHall
      ? { status: "ready", label: TEXT.resumeChallenge }
      : { status: "blocked", label: TEXT.inChallenge };
  }
  if (building.level_capped) return { status: "blocked", label: TEXT.needTownHall };

  const label = `${isTownHall ? TEXT.challenge : TEXT.upgrade}: ${building.upgrade_cost} ${TEXT.goldUnit}`;
  return { status: gold < building.upgrade_cost ? "blocked" : "ready", label };
}
