import type { AnswerResult } from "../../api/client";
import { MESSAGES } from "./constants";

type Reward = Pick<AnswerResult, "gold_earned" | "gold_lost" | "knowledge_earned">;

export function describeVictory(reward: Reward): string {
  const earned = MESSAGES.reward(reward.gold_earned, reward.knowledge_earned);
  if (reward.gold_lost === 0) return earned;
  return `${earned} ${MESSAGES.goldLost(reward.gold_lost)}`;
}
