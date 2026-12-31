import { ROAD } from "./constants";

export type Area = { x: number; y: number; columns: number; rows: number };

export const contains = ({ x, y, columns, rows }: Area, column: number, row: number) =>
  column >= x && column < x + columns && row >= y && row < y + rows;

/** Chọn ô đường có viền cỏ đúng phía, để các đoạn cắt nhau liền thành một con đường. */
export function roadTileAt(roads: readonly Area[], x: number, y: number): number | null {
  const isRoad = (column: number, row: number) =>
    roads.some((road) => contains(road, column, row));
  if (!isRoad(x, y)) return null;

  const column = edgeIndex(isRoad(x - 1, y), isRoad(x + 1, y));
  const row = edgeIndex(isRoad(x, y - 1), isRoad(x, y + 1));
  if (column !== 1 || row !== 1) return ROAD.edges[row][column];

  const corner = ROAD.corners.find(({ side: [dx, dy] }) => !isRoad(x + dx, y + dy));
  return corner?.tile ?? ROAD.edges[1][1];
}

/** 0 là mép đầu, 1 là ở giữa, 2 là mép cuối. */
function edgeIndex(hasBefore: boolean, hasAfter: boolean): 0 | 1 | 2 {
  if (!hasBefore) return 0;
  return hasAfter ? 1 : 2;
}
