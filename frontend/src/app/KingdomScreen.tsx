"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import type { Building, Kingdom } from "../api/client";
import { BuildingDialog } from "../features/kingdom/BuildingDialog";
import { upgradeState } from "../features/kingdom/upgradeState";
import { useGold } from "../features/kingdom/useGold";
import { useKingdom } from "../features/kingdom/useKingdom";
import { KingdomMap } from "../features/map/KingdomMap";
import type { Place } from "../features/map/layouts";
import { useReviews } from "../features/reviews/useReviews";
import { ROUTES, type Route } from "./constants";

const DOORS: Record<Exclude<Place, Building["name"]>, Route> = {
  oracle: ROUTES.skills,
  boss: ROUTES.battle,
  garden: ROUTES.notebook,
};

export function KingdomScreen() {
  const { data, dataUpdatedAt } = useKingdom();
  return data ? <KingdomGround kingdom={data} loadedAt={dataUpdatedAt} /> : null;
}

function KingdomGround({ kingdom, loadedAt }: { kingdom: Kingdom; loadedAt: number }) {
  const router = useRouter();
  const [openName, setOpenName] = useState<Building["name"] | null>(null);
  const gold = useGold(kingdom, loadedAt);
  const dueCount = useReviews().data?.due_count;
  const building = kingdom.buildings.find(({ name }) => name === openName);

  const signs = Object.fromEntries(
    kingdom.buildings.map((each) => [each.name, signOf(each, gold, kingdom.has_open_challenge)]),
  );

  function visit(place: Place) {
    if (place === "oracle" || place === "boss" || place === "garden") router.push(DOORS[place]);
    else setOpenName(place);
  }

  return (
    <>
      <KingdomMap signs={{ ...signs, garden: { dueCount } }} onVisit={visit} />
      {building && (
        <BuildingDialog
          building={building}
          kingdom={kingdom}
          loadedAt={loadedAt}
          onStudy={() => router.push(ROUTES.academy)}
          onChallenge={() => router.push(ROUTES.trial)}
          onClose={() => setOpenName(null)}
        />
      )}
    </>
  );
}

function signOf(building: Building, gold: number, hasOpenChallenge: boolean) {
  const { status } = upgradeState({ building, gold, hasOpenChallenge });
  return { level: building.level, canUpgrade: status === "ready" };
}
