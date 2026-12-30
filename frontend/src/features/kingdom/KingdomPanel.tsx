import { useEffect, useState } from "react";
import type { Building, Kingdom } from "../../api/client";
import { goldAt } from "./gold";
import { useUpgrade } from "./useKingdom";

const BUILDING_NAMES: Record<Building["name"], string> = {
  town_hall: "Tòa Thị Chính",
  academy: "Học Viện",
  treasury: "Kho Báu",
};

export function KingdomPanel({ kingdom, loadedAt }: { kingdom: Kingdom; loadedAt: number }) {
  const [now, setNow] = useState(Date.now);
  const upgrade = useUpgrade();

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(timer);
  }, []);

  const gold = goldAt(kingdom, now - loadedAt);

  return (
    <section className="panel">
      <h2>Thành trì</h2>
      <dl className="stats">
        <div>
          <dt>Vàng</dt>
          <dd>
            {gold} / {kingdom.gold_capacity}
          </dd>
        </div>
        <div>
          <dt>Điểm Tri Thức</dt>
          <dd>{kingdom.knowledge_points}</dd>
        </div>
        <div>
          <dt>Combo</dt>
          <dd>{kingdom.combo}</dd>
        </div>
      </dl>
      <ul className="card-list">
        {kingdom.buildings.map((building) => (
          <li key={building.name}>
            <div>
              <strong>{BUILDING_NAMES[building.name]}</strong>
              <span>Cấp {building.level}</span>
            </div>
            <button
              type="button"
              disabled={upgrade.isPending || building.level_capped || gold < building.upgrade_cost}
              onClick={() => upgrade.mutate(building)}
            >
              {building.level_capped
                ? "Cần nâng Tòa Thị Chính"
                : `Nâng cấp: ${building.upgrade_cost} vàng`}
            </button>
          </li>
        ))}
      </ul>
      {upgrade.error && <p role="alert">{upgrade.error.message}</p>}
    </section>
  );
}
