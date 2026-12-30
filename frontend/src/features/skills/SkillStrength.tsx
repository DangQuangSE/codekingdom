import type { Skill } from "../../api/client";
import { describeStrength, METER_MAX, METER_MIN } from "./strength";

export function SkillStrength({ skill }: { skill: Skill }) {
  return (
    <>
      <span>{describeStrength(skill)}</span>
      {skill.strength !== "unknown" && skill.rating !== null && (
        <meter
          min={METER_MIN}
          max={METER_MAX}
          value={skill.rating}
          aria-label={`Trình độ ${skill.rating} điểm`}
        />
      )}
    </>
  );
}
