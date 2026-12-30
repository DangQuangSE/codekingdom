import type { Skill } from "../../api/client";
import { STRENGTH_NAMES, TEXT } from "./constants";

type Input = Pick<Skill, "strength" | "rating" | "answered_count">;

export function describeStrength({ strength, rating, answered_count }: Input): string {
  const name = STRENGTH_NAMES[strength];
  if (strength === "unknown") return `${name} (${answered_count} ${TEXT.questions})`;
  return `${name}, ${rating} ${TEXT.points}`;
}
