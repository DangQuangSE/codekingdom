import { expect, test } from "vitest";
import type { Building } from "../../api/client";
import { upgradeState } from "./upgradeState";

const townHall: Building = { name: "town_hall", level: 1, upgrade_cost: 150, level_capped: false };
const academy: Building = { name: "academy", level: 1, upgrade_cost: 80, level_capped: false };

test("đủ vàng thì nâng được", () => {
  expect(upgradeState({ building: academy, gold: 80, hasOpenChallenge: false })).toEqual({
    status: "ready",
    label: "Nâng cấp: 80 vàng",
  });
  expect(upgradeState({ building: academy, gold: 79, hasOpenChallenge: false }).status).toBe(
    "blocked",
  );
});

test("Tòa Thị Chính nâng bằng thử thách", () => {
  expect(upgradeState({ building: townHall, gold: 150, hasOpenChallenge: false }).label).toBe(
    "Thử thách: 150 vàng",
  );
});

test("công trình chạm giới hạn thì báo cần nâng Tòa Thị Chính", () => {
  const capped = { ...academy, level_capped: true };
  expect(upgradeState({ building: capped, gold: 999, hasOpenChallenge: false })).toEqual({
    status: "blocked",
    label: "Cần nâng Tòa Thị Chính",
  });
});

test("đang làm thử thách thì chỉ tiếp tục được thử thách", () => {
  expect(upgradeState({ building: townHall, gold: 0, hasOpenChallenge: true }).status).toBe("ready");
  expect(upgradeState({ building: academy, gold: 999, hasOpenChallenge: true }).status).toBe(
    "blocked",
  );
});
