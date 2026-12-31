import { expect, test } from "vitest";
import { describeProgress, slotState } from "./progress";

test("nói rõ còn thiếu bao nhiêu câu đúng", () => {
  expect(describeProgress({ answered: 2, total: 5, correct: 1, pass_mark: 4 })).toBe(
    "Đã trả lời 2/5 câu, đúng 1. Cần đúng 4.",
  );
});

test("ô tiến độ xếp câu đúng, câu sai rồi câu chưa làm", () => {
  const states = [0, 1, 2, 3, 4].map((index) => slotState(index, { answered: 3, correct: 2 }));
  expect(states).toEqual(["right", "right", "wrong", "open", "open"]);
});
