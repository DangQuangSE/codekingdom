import type { Skill } from "../../api/client";

export const METER_MIN = 800;
export const METER_MAX = 1600;

const STRENGTH_NAMES: Record<Skill["strength"], string> = {
  unknown: "Chưa đủ dữ liệu",
  weak: "Còn yếu",
  average: "Khá",
  strong: "Vững",
};

type Input = Pick<Skill, "strength" | "rating" | "answered_count">;

export function describeStrength({ strength, rating, answered_count }: Input): string {
  const name = STRENGTH_NAMES[strength];
  if (strength === "unknown") return `${name} (${answered_count} câu)`;
  return `${name}, ${rating} điểm`;
}
