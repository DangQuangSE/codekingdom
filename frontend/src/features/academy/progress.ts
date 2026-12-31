import type { Challenge } from "../../api/client";
import { MESSAGES } from "./constants";

type Progress = Pick<Challenge, "answered" | "total" | "correct" | "pass_mark">;

export function describeProgress({ answered, total, correct, pass_mark }: Progress): string {
  return `${MESSAGES.progress(answered, total, correct)} ${MESSAGES.passMark(pass_mark)}`;
}

/** Câu đúng xếp trước, rồi tới câu sai, rồi tới câu chưa làm. */
export function slotState(
  index: number,
  { answered, correct }: Pick<Progress, "answered" | "correct">,
): "right" | "wrong" | "open" {
  if (index < correct) return "right";
  return index < answered ? "wrong" : "open";
}
