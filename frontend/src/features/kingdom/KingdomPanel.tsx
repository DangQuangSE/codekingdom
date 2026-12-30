import { useEffect, useState } from "react";
import type { Kingdom } from "../../api/client";
import { BUILDING_NAMES, TEXT, TICK_MS } from "./constants";
import { goldAt } from "./gold";
import { UpgradeButton } from "./UpgradeButton";
import { useUpgrade } from "./useKingdom";

type Props = { kingdom: Kingdom; loadedAt: number; onChallenge: () => void };

export function KingdomPanel({ kingdom, loadedAt, onChallenge }: Props) {
  const [now, setNow] = useState(Date.now);
  const upgrade = useUpgrade();

  useEffect(() => {
    const timer = setInterval(() => setNow(Date.now()), TICK_MS);
    return () => clearInterval(timer);
  }, []);

  const gold = goldAt(kingdom, now - loadedAt);

  return (
    <section className="panel">
      <h2>{TEXT.title}</h2>
      <dl className="stats">
        <div>
          <dt>{TEXT.gold}</dt>
          <dd>
            {gold} / {kingdom.gold_capacity}
          </dd>
        </div>
        <div>
          <dt>{TEXT.knowledge}</dt>
          <dd>{kingdom.knowledge_points}</dd>
        </div>
        <div>
          <dt>{TEXT.combo}</dt>
          <dd>{kingdom.combo}</dd>
        </div>
      </dl>
      <ul className="card-list">
        {kingdom.buildings.map((building) => (
          <li key={building.name}>
            <div>
              <strong>{BUILDING_NAMES[building.name]}</strong>
              <span>
                {TEXT.level} {building.level}
              </span>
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
