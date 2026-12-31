import { BUILDING_NAMES } from "../../api/labels";
import type { SpriteName } from "../../components/tiles";
import type { Place } from "./layouts";

export const HUNDRED = 100;

export const GRASS = { plain: 0, tufts: 1, flowers: 2 } as const;
export const TREES = [16, 28, 5, 28, 16, 5, 15] as const;

export const ROAD = {
  /** Theo hàng rồi theo cột: mép đầu, ở giữa, mép cuối. */
  edges: [
    [12, 13, 14],
    [24, 25, 26],
    [36, 37, 38],
  ],
  /** Ô có cỏ ở đúng một góc, dùng tại chỗ hai đoạn đường cắt nhau. */
  corners: [
    { side: [-1, -1], tile: 39 },
    { side: [1, -1], tile: 40 },
    { side: [-1, 1], tile: 42 },
    { side: [1, 1], tile: 41 },
  ],
} as const;

/** Phần trăm số ô có hoa, có cỏ, có cây. */
export const FLOWER_CHANCE = 4;
export const TUFT_CHANCE = 38;
export const TREE_CHANCE = { forest: 66, village: 8 } as const;
export const TREE_MARGIN = 1;

/** Số ô rừng vẽ thêm ngoài vùng chơi. */
export const BLEED = 16;

export const TALL_SCREEN = "(max-aspect-ratio: 3/4)";

export const PLACES: readonly Place[] = [
  "town_hall",
  "academy",
  "treasury",
  "oracle",
  "garden",
  "boss",
];

export const PLACE_NAMES: Record<Place, string> = {
  ...BUILDING_NAMES,
  oracle: "Tháp Oracle",
  boss: "Hang Boss",
  garden: "Vườn Bug",
};

export const TEXT = {
  map: "Bản đồ vương quốc",
  level: "Cấp",
  upgradable: "Nâng cấp được",
} as const;

export const MESSAGES = {
  due: (count: number) => `${count} câu đến hạn`,
} as const;

type Point = readonly [x: number, y: number];
export type Walk = { sprite: SpriteName; from: Point; to: Point; seconds: number };

/** Dân làng đi qua lại giữa hai điểm. */
export const WALKS: Record<"wide" | "tall", readonly Walk[]> = {
  wide: [
    { sprite: "villager", from: [6, 6.7], to: [12, 6.7], seconds: 18 },
    { sprite: "knight", from: [13, 8], to: [13, 12], seconds: 14 },
    { sprite: "farmer", from: [21, 6.5], to: [15, 6.5], seconds: 18 },
    { sprite: "princess", from: [11, 13.7], to: [17, 13.7], seconds: 17 },
    { sprite: "elder", from: [14, 12], to: [14, 8], seconds: 20 },
  ],
  tall: [
    { sprite: "villager", from: [1, 12.8], to: [8, 12.8], seconds: 20 },
    { sprite: "knight", from: [5, 7], to: [5, 11], seconds: 13 },
    { sprite: "farmer", from: [6, 21], to: [6, 14], seconds: 20 },
    { sprite: "princess", from: [5, 15], to: [5, 20], seconds: 16 },
  ],
};

/** Cấp dùng cho cảnh ở màn hình mở đầu. */
export const VIEW_LEVEL = 4;
