import type { Skill } from "../../api/client";
import { METER_MAX, METER_MIN, meterLabel } from "./constants";
import { describeStrength } from "./strength";

export function SkillStrength({ skill }: { skill: Skill }) {
  return (
    <>
      <span>{describeStrength(skill)}</span>
      {skill.strength !== "unknown" && skill.rating !== null && (
        <meter
          min={METER_MIN}
          max={METER_MAX}
          value={skill.rating}
          aria-label={meterLabel(skill.rating)}
        />
      )}
    </>
  );
}
