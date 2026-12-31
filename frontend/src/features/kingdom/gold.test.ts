import { expect, test } from "vitest";
import type { Kingdom } from "../../api/client";
import { goldAt } from "./gold";

const kingdom: Kingdom = {
  gold: 10,
  gold_rate_per_hour: 60,
  gold_capacity: 200,
  knowledge_points: 0,
  combo: 0,
  has_open_challenge: false,
  buildings: [],
};

test("vàng tăng theo thời gian", () => {
  expect(goldAt(kingdom, 90_000)).toBe(11);
});

test("vàng dừng ở sức chứa", () => {
  expect(goldAt(kingdom, 1e12)).toBe(200);
});

test("đồng hồ lùi không làm vàng giảm", () => {
  expect(goldAt(kingdom, -5_000)).toBe(10);
});
