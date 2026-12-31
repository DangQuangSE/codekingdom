import type { Battle } from "../../api/client";
import { BossArt } from "./BossArt";
import { MESSAGES, TEXT } from "./constants";

export function BattleStatus({ battle }: { battle: Battle }) {
  return (
    <div className="battle">
      <BossArt />
      <HealthBar name={TEXT.boss} health={battle.boss_health} max={battle.boss_max_health} />
      <HealthBar name={TEXT.castle} health={battle.castle_health} max={battle.castle_max_health} />
      {battle.status === "open" && (
        <p className="meta">{MESSAGES.nextHit(battle.seconds_to_next_hit)}</p>
      )}
    </div>
  );
}

type HealthBarProps = { name: string; health: number; max: number };

function HealthBar({ name, health, max }: HealthBarProps) {
  return (
    <label>
      {MESSAGES.health(name, health, max)}
      <meter min={0} max={max} value={health} />
    </label>
  );
}
