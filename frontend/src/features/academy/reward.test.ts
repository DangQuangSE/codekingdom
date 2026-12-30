import { expect, test } from "vitest";
import { describeReward } from "./reward";

const reward = { gold_earned: 20, gold_lost: 0, knowledge_earned: 1, combo: 3 };

test("liệt kê phần thưởng", () => {
  expect(describeReward(reward)).toBe("+20 vàng, +1 Điểm Tri Thức, combo 3.");
});

test("báo phần vàng bị mất khi Kho Báu đầy", () => {
  expect(describeReward({ ...reward, gold_earned: 5, gold_lost: 15 })).toBe(
    "+5 vàng, +1 Điểm Tri Thức, combo 3. Kho Báu đầy nên mất 15 vàng.",
  );
});
