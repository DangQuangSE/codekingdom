import type { CSSProperties, ReactNode } from "react";
import type { Kingdom } from "../../api/client";
import { Sprite } from "../../components/Sprite";
import type { SpriteName } from "../../components/tiles";
import { useChange } from "../../components/useChange";
import { FULL, MIN_GAIN, TEXT } from "./constants";
import styles from "./ResourceBar.module.css";
import { useGold } from "./useGold";

export function ResourceBar({ kingdom, loadedAt }: { kingdom: Kingdom; loadedAt: number }) {
  const gold = useGold(kingdom, loadedAt);
  const { gold_capacity: capacity, knowledge_points: knowledge, combo } = kingdom;
  const filled: CSSProperties = { "--filled": `${(gold / capacity) * FULL}%` };
  return (
    <dl className={styles.bar}>
      <Resource label={TEXT.gold} sprite="coin" amount={gold}>
        <span className={styles.gold} style={filled} data-full={gold >= capacity}>
          {gold}/{capacity}
        </span>
      </Resource>
      <Resource label={TEXT.knowledge} sprite="potion" amount={knowledge}>
        {knowledge}
      </Resource>
      <Resource label={TEXT.combo} sprite="sword" amount={combo}>
        ×{combo}
      </Resource>
    </dl>
  );
}

type ResourceProps = { label: string; sprite: SpriteName; amount: number; children: ReactNode };

function Resource({ label, sprite, amount, children }: ResourceProps) {
  const { delta, count } = useChange(amount);
  return (
    <div className={styles.resource}>
      <dt className={styles.label}>{label}</dt>
      <dd className={styles.amount}>
        <Sprite key={count} name={sprite} className={styles.icon} />
        {children}
        {delta >= MIN_GAIN && (
          <span key={`gain-${count}`} className={styles.gain} aria-hidden="true">
            +{delta}
          </span>
        )}
      </dd>
    </div>
  );
}
