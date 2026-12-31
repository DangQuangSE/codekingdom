import { expect, test } from "vitest";
import { planRoom } from "./Room";
import { ROOM } from "./tiles";

test("phòng có tường phía trên, sàn phía dưới và đồ đạc đúng chỗ", () => {
  const furniture = [{ x: 3, y: 1, tiles: [[7]] }];
  const { picture } = planRoom({ columns: 4, rows: 5, floor: "wood", furniture });
  const [shell, shelf] = picture.stamps;
  const rowAt = (y: number) => shell?.tiles[ROOM.bleed + y];

  expect(rowAt(ROOM.wallRows - 1)).toContain(ROOM.wall.common);
  expect(rowAt(ROOM.wallRows)?.every((tile) => tile === ROOM.floors.wood.shadow)).toBe(true);
  expect(rowAt(ROOM.wallRows + 1)).toContain(ROOM.floors.wood.common);
  expect(shelf).toMatchObject({ x: ROOM.bleed + 3, y: ROOM.bleed + 1 });
});
