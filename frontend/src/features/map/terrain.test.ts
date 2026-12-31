import { expect, test } from "vitest";
import { PLACES } from "./constants";
import { TALL_LAYOUT, WIDE_LAYOUT } from "./layouts";
import { buildTerrain, placeBuilding } from "./terrain";

const MAX_LEVEL = 99;

test.each([
  ["ngang", WIDE_LAYOUT],
  ["dọc", TALL_LAYOUT],
])("bản đồ %s: công trình cấp cao nhất nằm trọn và không đè nhau", (_, layout) => {
  const taken = new Set<string>();
  for (const place of PLACES) {
    const { left, top, picture } = placeBuilding(place, MAX_LEVEL, layout.spots[place]);
    expect(left).toBeGreaterThanOrEqual(0);
    expect(top).toBeGreaterThanOrEqual(0);
    expect(left + picture.columns).toBeLessThanOrEqual(layout.columns);
    expect(top + picture.rows).toBeLessThan(layout.rows);
    for (let x = left; x < left + picture.columns; x++) {
      for (let y = top; y < top + picture.rows; y++) {
        expect(taken).not.toContain(`${x},${y}`);
        taken.add(`${x},${y}`);
      }
    }
  }
});

test("công trình lớn lên mà chân vẫn đứng yên", () => {
  const spot = { center: 10, bottom: 9 };
  const small = placeBuilding("town_hall", 1, spot);
  const grand = placeBuilding("town_hall", MAX_LEVEL, spot);
  expect(grand.picture.columns).toBeGreaterThan(small.picture.columns);
  expect(small.top + small.picture.rows).toBe(9);
  expect(grand.top + grand.picture.rows).toBe(9);
});

test("bản đồ không đổi giữa hai lần vẽ", () => {
  expect(buildTerrain(WIDE_LAYOUT)).toEqual(buildTerrain(WIDE_LAYOUT));
});
