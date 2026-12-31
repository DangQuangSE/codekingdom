import type { SkillMap } from "../../api/client";
import { FocusedHeading } from "../../components/FocusedHeading";
import { TEXT, TOPIC_NAMES, TOPICS, unlockHint } from "./constants";
import { SkillNode } from "./SkillNode";
import styles from "./SkillScreen.module.css";
import { useSkills, useUnlockSkill } from "./useSkills";

export function SkillScreen({ knowledgePoints }: { knowledgePoints: number }) {
  const skills = useSkills();
  return (
    <section className={styles.sky}>
      <FocusedHeading>{TEXT.title}</FocusedHeading>
      {skills.isPending && <p>{TEXT.loading}</p>}
      {skills.error && <p role="alert">{skills.error.message}</p>}
      {skills.data && <SkillTree skillMap={skills.data} knowledgePoints={knowledgePoints} />}
    </section>
  );
}

type Props = { skillMap: SkillMap; knowledgePoints: number };

function SkillTree({ skillMap, knowledgePoints }: Props) {
  const unlock = useUnlockSkill();
  const canUnlock = !unlock.isPending && knowledgePoints >= skillMap.unlock_cost;
  return (
    <>
      <p>{unlockHint(skillMap.unlock_cost, knowledgePoints)}</p>
      {unlock.error && <p role="alert">{unlock.error.message}</p>}
      <div className={styles.branches}>
        {TOPICS.map((topic) => (
          <div key={topic}>
            <h3 className={styles.topic}>{TOPIC_NAMES[topic]}</h3>
            <ul className={styles.branch}>
              {skillMap.skills
                .filter((skill) => skill.topic === topic)
                .map((skill) => (
                  <SkillNode
                    key={skill.name}
                    skill={skill}
                    canUnlock={canUnlock}
                    onUnlock={() => unlock.mutate(skill.name)}
                  />
                ))}
            </ul>
          </div>
        ))}
      </div>
    </>
  );
}
