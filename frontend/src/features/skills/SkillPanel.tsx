import type { Skill, SkillMap } from "../../api/client";
import { SKILL_NAMES } from "../../api/labels";
import { SkillStrength } from "./SkillStrength";
import { useSkills, useUnlockSkill } from "./useSkills";

const TOPIC_NAMES: Record<Skill["topic"], string> = { python: "Python", sql: "SQL" };

export function SkillPanel({ knowledgePoints }: { knowledgePoints: number }) {
  const skills = useSkills();
  return (
    <section className="panel">
      <h2>Kỹ năng</h2>
      {skills.isPending && <p>Đang tải kỹ năng…</p>}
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
      <p className="meta">
        Câu hỏi chỉ lấy từ kỹ năng đã mở. Mở thêm một kỹ năng tốn {skillMap.unlock_cost} Điểm Tri
        Thức, bạn đang có {knowledgePoints}.
      </p>
      {(["python", "sql"] as const).map((topic) => (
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
                      aria-label={`Mở kỹ năng ${SKILL_NAMES[skill.name]}`}
                      disabled={!canUnlock}
                      onClick={() => unlock.mutate(skill.name)}
                    >
                      Mở kỹ năng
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
