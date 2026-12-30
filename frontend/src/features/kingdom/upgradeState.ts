import type { Building } from "../../api/client";

export type UpgradeState =
  | { status: "ready"; label: string }
  | { status: "blocked"; label: string };

type Input = { building: Building; gold: number; hasOpenChallenge: boolean };

export function upgradeState({ building, gold, hasOpenChallenge }: Input): UpgradeState {
  const isTownHall = building.name === "town_hall";
  if (hasOpenChallenge) {
    return isTownHall
      ? { status: "ready", label: "Tiếp tục thử thách" }
      : { status: "blocked", label: "Đang làm thử thách" };
  }
  if (building.level_capped) return { status: "blocked", label: "Cần nâng Tòa Thị Chính" };

  const label = `${isTownHall ? "Thử thách" : "Nâng cấp"}: ${building.upgrade_cost} vàng`;
  return { status: gold < building.upgrade_cost ? "blocked" : "ready", label };
}
