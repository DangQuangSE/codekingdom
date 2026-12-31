import { planRoom } from "../../components/Room";
import { FURNITURE, SPRITES, type SpriteName } from "../../components/tiles";

const { shelf, table, grille } = FURNITURE;
const { banner } = SPRITES;

export const CLASSROOM = planRoom({
  columns: 12,
  rows: 5,
  floor: "wood",
  furniture: [
    { x: -1, y: 0, tiles: [[banner, null, null, null, banner, null, null, null, null, null, null, null, null, banner]] },
    { x: -5, y: 1, tiles: [[shelf, shelf, shelf]] },
    { x: 14, y: 1, tiles: [[shelf, shelf, shelf]] },
    { x: -4, y: 3, tiles: [[table, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, table]] },
    // Phần dưới chỉ lộ ra khi khung cảnh cao, ở bố cục hai cột.
    { x: 1, y: -2, tiles: [[grille, null, null, shelf, shelf, shelf, null, null, null, grille]] },
    { x: 1, y: 7, tiles: [[table, null, null, null, table, null, null, null, table]] },
  ],
});

export const ORACLE_SPOT = { x: 2, y: 4.7, scale: 3 } as const;

/** Học trò ngồi quanh lớp, đặt theo ô của căn phòng. */
export const STUDENTS: readonly { name: SpriteName; x: number; y: number }[] = [
  { name: "princess", x: -2.6, y: 3.6 },
  { name: "villager", x: 14.8, y: 3.6 },
  { name: "farmer", x: 2.6, y: 7.5 },
  { name: "princess", x: 6.6, y: 7.5 },
  { name: "ranger", x: 10.6, y: 7.5 },
];
