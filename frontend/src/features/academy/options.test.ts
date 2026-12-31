import { expect, test } from "vitest";
import type { AnswerResult } from "../../api/client";
import { isShortcut, optionForKey, optionLetter, optionState } from "./options";

const graded: AnswerResult = {
  is_correct: false,
  correct_answer: "2",
  explanation: "",
  gold_earned: 0,
  gold_lost: 0,
  knowledge_earned: 0,
  combo: 0,
  review: null,
  challenge: null,
  battle: null,
};

test("chưa chấm thì mọi đáp án như nhau", () => {
  expect(optionState("1", undefined)).toBe("open");
  expect(optionState("1", { answer: "1", result: undefined })).toBe("open");
});

test("trả lời sai thì chỉ ra cả câu đã chọn và đáp án đúng", () => {
  const reply = { answer: "1", result: graded };
  expect(optionState("1", reply)).toBe("wrong");
  expect(optionState("2", reply)).toBe("right");
  expect(optionState("3", reply)).toBe("other");
});

test("chọn bằng chữ cái hoặc chữ số", () => {
  const options = ["x", "y", "z"];
  expect(optionForKey(options, "b")).toBe("y");
  expect(optionForKey(options, "C")).toBe("z");
  expect(optionForKey(options, "1")).toBe("x");
  expect(optionForKey(options, "9")).toBeUndefined();
  expect(optionForKey(options, "Enter")).toBeUndefined();
  expect(optionLetter(1)).toBe("B");
});

test("không nhận tổ hợp phím của trình duyệt", () => {
  const plain = { ctrlKey: false, metaKey: false, altKey: false, repeat: false };
  expect(isShortcut(plain)).toBe(true);
  expect(isShortcut({ ...plain, ctrlKey: true })).toBe(false);
  expect(isShortcut({ ...plain, repeat: true })).toBe(false);
});
