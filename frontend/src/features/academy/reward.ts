import type { AnswerResult } from "../../api/client";
import { MESSAGES } from "./constants";

type Reward = Pick<AnswerResult, "gold_earned" | "gold_lost" | "knowledge_earned" | "combo">;

export function describeReward(reward: Reward): string {
  const parts = [
    MESSAGES.gold(reward.gold_earned),
    MESSAGES.knowledge(reward.knowledge_earned),
    MESSAGES.combo(reward.combo),
  ];
  const earned = `${parts.join(", ")}.`;
  if (reward.gold_lost === 0) return earned;
  return `${earned} ${MESSAGES.goldLost(reward.gold_lost)}`;
}
