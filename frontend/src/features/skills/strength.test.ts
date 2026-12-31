import { expect, test } from "vitest";
import { describeStrength } from "./strength";

test("ít câu quá thì chưa kết luận", () => {
  expect(describeStrength({ strength: "unknown", rating: 1500, answered_count: 3 })).toBe(
    "Chưa đủ dữ liệu (3 câu)",
  );
});

test("đủ dữ liệu thì nói mức và điểm", () => {
  expect(describeStrength({ strength: "weak", rating: 1088, answered_count: 7 })).toBe(
    "Còn yếu, 1088 điểm",
  );
});
