import { expect, test } from "vitest";
import { describeDue, describeNotebook } from "./schedule";

const dueAt = new Date(2027, 0, 5, 12).toISOString();

test("câu đến hạn", () => {
  expect(describeDue({ is_due: true, due_at: dueAt })).toBe("Đến hạn ôn");
});

test("câu chưa đến hạn thì hiện ngày", () => {
  expect(describeDue({ is_due: false, due_at: dueAt })).toMatch(/^Ôn vào 05[/-]01$/);
});

test("tóm tắt cuốn sổ", () => {
  expect(describeNotebook({ due_count: 2, open_count: 5 })).toBe("5 bug chưa vá, 2 câu đến hạn.");
});
