import { expect, test } from "vitest";
import { describeProgress } from "./progress";

test("nói rõ còn thiếu bao nhiêu câu đúng", () => {
  expect(describeProgress({ answered: 2, total: 5, correct: 1, pass_mark: 4 })).toBe(
    "Đã trả lời 2/5 câu, đúng 1. Cần đúng 4.",
  );
});
