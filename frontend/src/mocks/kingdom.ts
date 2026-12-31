import { http, HttpResponse } from "msw";
import type { Building } from "../api/client";
import { kingdom } from "./data";
import { refuse } from "./refuse";
import { isSignedIn } from "./session";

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
  if (building.level_capped) return refuse("LEVEL_CAPPED");
  if (kingdom.gold >= building.upgrade_cost) return null;
  return refuse("NOT_ENOUGH_GOLD");
}

export const kingdomHandlers = [
  http.get("/api/kingdom", () =>
    isSignedIn() ? HttpResponse.json(kingdom) : refuse("NOT_SIGNED_IN"),
  ),
  http.post("/api/buildings/:name/upgrade", ({ params }) => {
    const building = findBuilding(params.name);
    if (!building || building.name === "town_hall") {
      return refuse("CHALLENGE_REQUIRED");
    }
    if (kingdom.has_open_challenge) {
      return refuse("CHALLENGE_OPEN");
    }
    const refusal = upgradeRefusal(building);
    if (refusal) return refusal;
    payAndLevelUp(building);
    return HttpResponse.json(kingdom);
  }),
];
