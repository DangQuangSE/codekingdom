import { expect, test } from "vitest";
import { ROAD } from "./constants";
import { roadTileAt } from "./road";

const crossing = [
  { x: 0, y: 4, columns: 10, rows: 2 },
  { x: 4, y: 0, columns: 2, rows: 10 },
];

test("ngoài đường thì không có ô nào", () => {
  expect(roadTileAt(crossing, 0, 0)).toBeNull();
});

test("mép đường quay viền cỏ ra ngoài", () => {
  expect(roadTileAt(crossing, 0, 4)).toBe(ROAD.edges[0][0]);
  expect(roadTileAt(crossing, 2, 5)).toBe(ROAD.edges[2][1]);
  expect(roadTileAt(crossing, 5, 9)).toBe(ROAD.edges[2][2]);
});

test("ngã tư chỉ còn cỏ ở góc", () => {
  expect(roadTileAt(crossing, 4, 4)).toBe(ROAD.corners[0].tile);
  expect(roadTileAt(crossing, 5, 5)).toBe(ROAD.corners[3].tile);
});
