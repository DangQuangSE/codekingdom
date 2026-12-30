import { useEffect, useState } from "react";
import type { Building, Kingdom } from "../../api/client";
import { goldAt } from "./gold";
import { UpgradeButton } from "./UpgradeButton";
import { useUpgrade } from "./useKingdom";

const BUILDING_NAMES: Record<Building["name"], string> = {
  town_hall: "Tòa Thị Chính",
  academy: "Học Viện",
  treasury: "Kho Báu",
};

type Props = { kingdom: Kingdom; loadedAt: number; onChallenge: () => void };

export function KingdomPanel({ kingdom, loadedAt, onChallenge }: Props) {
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
            <UpgradeButton
              building={building}
              gold={gold}
              hasOpenChallenge={kingdom.has_open_challenge}
              isPending={upgrade.isPending}
              onUpgrade={() => upgrade.mutate(building)}
              onChallenge={onChallenge}
            />
          </li>
        ))}
      </ul>
      {upgrade.error && <p role="alert">{upgrade.error.message}</p>}
    </section>
  );
}
