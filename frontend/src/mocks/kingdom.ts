import { http, HttpResponse } from "msw";
import type { Building, Kingdom } from "../api/client";
import { refuse } from "./refuse";
import { isSignedIn } from "./session";

export const kingdom: Kingdom = {
  gold: 5000,
  gold_rate_per_hour: 60,
  gold_capacity: 5000,
  knowledge_points: 15,
  combo: 0,
  has_open_challenge: false,
  buildings: [
    { name: "town_hall", level: 1, upgrade_cost: 150, level_capped: false },
    { name: "academy", level: 1, upgrade_cost: 80, level_capped: true },
    { name: "treasury", level: 1, upgrade_cost: 100, level_capped: true },
  ],
};

/** Trừ vàng, tăng cấp, rồi tính lại công trình nào đang bị Tòa Thị Chính giới hạn. */
export function payAndLevelUp(building: Building) {
  kingdom.gold -= building.upgrade_cost;
  building.level += 1;
  building.upgrade_cost *= 2;
  const townHallLevel = findBuilding("town_hall")?.level ?? 1;
  for (const other of kingdom.buildings) {
    other.level_capped = other.name !== "town_hall" && other.level >= townHallLevel;
  }
}

export function findBuilding(name: unknown): Building | undefined {
  return kingdom.buildings.find((building) => building.name === name);
}

export function upgradeRefusal(building: Building) {
  if (building.level_capped) return refuse(409, "LEVEL_CAPPED", "Hãy nâng cấp Tòa Thị Chính trước.");
  if (kingdom.gold >= building.upgrade_cost) return null;
  return refuse(409, "NOT_ENOUGH_GOLD", "Không đủ vàng để nâng cấp.");
}

export const kingdomHandlers = [
  http.get("/api/kingdom", () =>
    isSignedIn() ? HttpResponse.json(kingdom) : refuse(401, "NOT_SIGNED_IN", "Hãy bắt đầu chơi."),
  ),
  http.post("/api/buildings/:name/upgrade", ({ params }) => {
    const building = findBuilding(params.name);
    if (!building || building.name === "town_hall") {
      return refuse(409, "CHALLENGE_REQUIRED", "Cần vượt qua chuỗi câu hỏi để nâng cấp.");
    }
    if (kingdom.has_open_challenge) {
      return refuse(409, "CHALLENGE_OPEN", "Hãy hoàn thành thử thách trước.");
    }
    const refusal = upgradeRefusal(building);
    if (refusal) return refusal;
    payAndLevelUp(building);
    return HttpResponse.json(kingdom);
  }),
];
