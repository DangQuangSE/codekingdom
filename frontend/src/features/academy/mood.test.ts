import { expect, test } from "vitest";
import { moodOf } from "./mood";

const idle = { isLoading: false, hasQuestion: false, isCorrect: undefined };

test("The Oracle phản ứng theo diễn biến", () => {
  expect(moodOf(idle)).toBe("greeting");
  expect(moodOf({ ...idle, hasQuestion: true })).toBe("asking");
  expect(moodOf({ ...idle, hasQuestion: true, isCorrect: true })).toBe("right");
  expect(moodOf({ ...idle, hasQuestion: true, isCorrect: false })).toBe("wrong");
});

test("đang tải thì chưa phản ứng với câu cũ", () => {
  expect(moodOf({ isLoading: true, hasQuestion: true, isCorrect: true })).toBe("thinking");
});
