import { MESSAGES } from "./constants";
import styles from "./Fighter.module.css";

type Props = {
  name: string;
  health: number;
  max: number;
  hit: { delta: number; count: number };
};

/** Tên, thanh máu, và số máu vừa mất bay lên. */
export function Fighter({ name, health, max, hit }: Props) {
  return (
    <label className={`pixel ${styles.fighter}`}>
      <span className={styles.name}>{name}</span>
      <meter min={0} max={max} value={health} />
      <span>{MESSAGES.health(health, max)}</span>
      {hit.delta < 0 && (
        <span key={hit.count} className={styles.damage} aria-hidden="true">
          {hit.delta}
        </span>
      )}
    </label>
  );
}
