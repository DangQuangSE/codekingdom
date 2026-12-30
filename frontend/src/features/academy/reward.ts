import type { AnswerResult } from "../../api/client";

type Reward = Pick<AnswerResult, "gold_earned" | "gold_lost" | "knowledge_earned" | "combo">;

export function describeReward(reward: Reward): string {
  const parts = [
    `+${reward.gold_earned} vàng`,
    `+${reward.knowledge_earned} Điểm Tri Thức`,
    `combo ${reward.combo}`,
  ];
  const earned = `${parts.join(", ")}.`;
  if (reward.gold_lost === 0) return earned;
  return `${earned} Kho Báu đầy nên mất ${reward.gold_lost} vàng.`;
}
