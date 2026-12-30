import { expect, test } from "vitest";
import { describeVictory } from "./reward";

test("ghi phần thưởng khi thắng", () => {
  expect(describeVictory({ gold_earned: 100, gold_lost: 0, knowledge_earned: 5 })).toBe(
    "+100 vàng, +5 Điểm Tri Thức.",
  );
});

test("nói rõ số vàng bị mất vì Kho Báu đầy", () => {
  expect(describeVictory({ gold_earned: 40, gold_lost: 60, knowledge_earned: 5 })).toBe(
    "+40 vàng, +5 Điểm Tri Thức. Kho Báu đầy nên mất 60 vàng.",
  );
});
