import type { Skill } from "../../api/client";
import { SKILL_NAMES } from "../../api/labels";
import { Sprite } from "../../components/Sprite";
import { LOCKED_SPRITE, STRENGTH_SPRITES, TEXT } from "./constants";
import styles from "./SkillNode.module.css";
import { SkillStrength } from "./SkillStrength";

type Props = { skill: Skill; canUnlock: boolean; onUnlock: () => void };

export function SkillNode({ skill, canUnlock, onUnlock }: Props) {
  const name = SKILL_NAMES[skill.name];
  return (
    <li className={styles.node} data-unlocked={skill.is_unlocked}>
      <Sprite
        key={String(skill.is_unlocked)}
        name={skill.is_unlocked ? STRENGTH_SPRITES[skill.strength] : LOCKED_SPRITE}
        className={styles.icon}
      />
      <div className={styles.info}>
        <strong className={`pixel ${styles.name}`}>{name}</strong>
        {skill.is_unlocked ? (
          <SkillStrength skill={skill} />
        ) : (
          <button
            type="button"
            className="primary"
            aria-label={`${TEXT.unlock} ${name}`}
            disabled={!canUnlock}
            onClick={onUnlock}
          >
            {TEXT.unlock}
          </button>
        )}
      </div>
    </li>
  );
}
