import type { SkillMap } from "../../api/client";
import { SKILL_NAMES } from "../../api/labels";
import { TEXT, TOPIC_NAMES, TOPICS, unlockHint } from "./constants";
import { SkillStrength } from "./SkillStrength";
import { useSkills, useUnlockSkill } from "./useSkills";

export function SkillPanel({ knowledgePoints }: { knowledgePoints: number }) {
  const skills = useSkills();
  return (
    <section className="panel">
      <h2>{TEXT.title}</h2>
      {skills.isPending && <p>{TEXT.loading}</p>}
      {skills.error && <p role="alert">{skills.error.message}</p>}
      {skills.data && <SkillMapView skillMap={skills.data} knowledgePoints={knowledgePoints} />}
    </section>
  );
}

type Props = { skillMap: SkillMap; knowledgePoints: number };

function SkillMapView({ skillMap, knowledgePoints }: Props) {
  const unlock = useUnlockSkill();
  const canUnlock = !unlock.isPending && knowledgePoints >= skillMap.unlock_cost;

  return (
    <>
      <p className="meta">{unlockHint(skillMap.unlock_cost, knowledgePoints)}</p>
      {TOPICS.map((topic) => (
        <div key={topic}>
          <h3>{TOPIC_NAMES[topic]}</h3>
          <ul className="card-list">
            {skillMap.skills
              .filter((skill) => skill.topic === topic)
              .map((skill) => (
                <li key={skill.name}>
                  <strong>{SKILL_NAMES[skill.name]}</strong>
                  {skill.is_unlocked ? (
                    <SkillStrength skill={skill} />
                  ) : (
                    <button
                      type="button"
                      aria-label={`${TEXT.unlock} ${SKILL_NAMES[skill.name]}`}
                      disabled={!canUnlock}
                      onClick={() => unlock.mutate(skill.name)}
                    >
                      {TEXT.unlock}
                    </button>
                  )}
                </li>
              ))}
          </ul>
        </div>
      ))}
      {unlock.error && <p role="alert">{unlock.error.message}</p>}
    </>
  );
}
