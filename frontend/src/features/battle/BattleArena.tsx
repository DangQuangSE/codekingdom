import type { Battle } from "../../api/client";
import { Actor } from "../../components/Actor";
import { Room } from "../../components/Room";
import { useChange } from "../../components/useChange";
import { ARENA, GHOST_SPOT, KNIGHT_SPOT } from "./arena";
import styles from "./BattleArena.module.css";
import { MESSAGES, STANDOFF, TEXT } from "./constants";
import { Fighter } from "./Fighter";

export function BattleArena({ battle }: { battle: Battle | undefined }) {
  const { status, ...health } = battle ?? STANDOFF;
  const castleHit = useChange(health.castle_health);
  const bossHit = useChange(health.boss_health);
  return (
    <Room scene={ARENA} className={styles.arena}>
      <div className={styles.sides}>
        <Fighter
          name={TEXT.castle}
          health={health.castle_health}
          max={health.castle_max_health}
          hit={castleHit}
        />
        <Fighter
          name={TEXT.boss}
          health={health.boss_health}
          max={health.boss_max_health}
          hit={bossHit}
        />
      </div>
      <div className={styles[`knight-${status}`]}>
        <Actor
          key={castleHit.count}
          name="knight"
          {...KNIGHT_SPOT}
          className={castleHit.delta < 0 ? styles.struck : styles.ready}
        />
      </div>
      <div className={styles[`ghost-${status}`]}>
        <Actor
          key={bossHit.count}
          name="ghost"
          {...GHOST_SPOT}
          className={bossHit.delta < 0 ? styles.struck : styles.floating}
        />
      </div>
      {battle?.status === "open" && (
        <p className={`pixel ${styles.countdown}`}>{MESSAGES.nextHit(battle.seconds_to_next_hit)}</p>
      )}
    </Room>
  );
}
