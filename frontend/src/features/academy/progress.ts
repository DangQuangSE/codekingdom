import type { Challenge } from "../../api/client";
import { MESSAGES } from "./constants";

type Progress = Pick<Challenge, "answered" | "total" | "correct" | "pass_mark">;

export function describeProgress({ answered, total, correct, pass_mark }: Progress): string {
  return `${MESSAGES.progress(answered, total, correct)} ${MESSAGES.passMark(pass_mark)}`;
}
