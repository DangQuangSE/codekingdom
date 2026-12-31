import { dungeon, SPRITES } from "../../components/tiles";
import type { Stamp, Tiles } from "../../components/TileCanvas";
import type { Place } from "./layouts";

const _ = null;
const BRICK = { left: dungeon(57), single: dungeon(58), right: dungeon(59) } as const;
const DARK = dungeon(0);

const TOWER_TOP = 102;

export const DECOR = { well: 104, cart: 57, logs: 106, target: 95, mushrooms: 29, sprouts: 17 } as const;

const SMALL_CASTLE: Tiles = [
  [TOWER_TOP, _, _, TOWER_TOP],
  [BRICK.single, 121, 121, BRICK.single],
  [BRICK.left, 111, 112, BRICK.right],
  [BRICK.left, 123, 124, BRICK.right],
];

const CASTLE: Tiles = [
  [_, TOWER_TOP, _, _, TOWER_TOP, _],
  [_, BRICK.single, 96, 98, BRICK.single, _],
  [96, BRICK.single, 121, 121, BRICK.single, 98],
  [120, BRICK.left, 111, 112, BRICK.right, 122],
  [BRICK.left, BRICK.left, 123, 124, BRICK.right, BRICK.right],
];

const GRAND_CASTLE: Tiles = [
  [_, _, TOWER_TOP, _, _, TOWER_TOP, _, _],
  [TOWER_TOP, _, BRICK.single, 96, 98, BRICK.single, _, TOWER_TOP],
  [BRICK.single, 96, BRICK.single, SPRITES.banner, SPRITES.banner, BRICK.single, 98, BRICK.single],
  [BRICK.single, 120, BRICK.single, 121, 121, BRICK.single, 122, BRICK.single],
  [BRICK.left, 126, BRICK.left, 111, 112, BRICK.right, 126, BRICK.right],
  [BRICK.left, 125, BRICK.left, 123, 124, BRICK.right, 125, BRICK.right],
];

const SCHOOL: Tiles = [
  [52, 53, 54],
  [64, 67, 66],
  [76, 89, 79],
];

const COLLEGE: Tiles = [
  [52, 53, 53, 54],
  [64, 65, 67, 66],
  [76, 88, 88, 79],
  [76, 88, 89, 79],
];

const UNIVERSITY: Tiles = [
  [_, _, _, _, TOWER_TOP],
  [52, 55, 53, 54, BRICK.single],
  [64, 65, 67, 66, BRICK.single],
  [76, 88, 88, 79, BRICK.single],
  [76, 88, 89, 79, BRICK.single],
];

const STOREHOUSE: Tiles = [
  [48, 49, 50],
  [60, 63, 62],
  [72, 85, 75],
];

const BANK: Tiles = [
  [48, 51, 49, 50],
  [60, 61, 63, 62],
  [72, 84, 85, 75],
  [_, SPRITES.closedChest, _, SPRITES.goldChest],
];

const GRAND_BANK: Tiles = [
  [48, 51, 49, 49, 50],
  [60, 61, 61, 61, 62],
  [60, 61, 63, 61, 62],
  [72, 84, 85, 84, 75],
  [SPRITES.goldChest, _, _, SPRITES.closedChest, SPRITES.goldChest],
];

const ORACLE_TOWER: Tiles = [
  [96, 98],
  [120, 122],
  [BRICK.left, BRICK.right],
  [90, 91],
];

/** Lớp tối phía sau cổng, vẽ trước cổng. */
const GATE_SHADOW: Tiles = [
  [DARK, DARK],
  [DARK, DARK],
];

const BOSS_GATE: Tiles = [
  [99, 100, 100, 101],
  [BRICK.left, 113, 114, BRICK.right],
  [BRICK.left, 123, 124, BRICK.right],
];

const DEAD_GROUND: Tiles = [
  [12, 13, 13, 13, 13, 14],
  [24, 25, 25, 25, 25, 26],
  [24, 25, 25, 25, 25, 26],
  [36, 37, 37, 37, 37, 38],
];

const GRAVES: Tiles = [
  [SPRITES.tombstone, _, _, _, _, SPRITES.cross],
  [_, _, _, _, _, _],
  [SPRITES.cross, SPRITES.tombstone, _, _, SPRITES.tombstone, SPRITES.tombstone],
];

const BUG_GARDEN: Tiles = [
  [44, 45, 45, 46],
  [56, SPRITES.beehive, SPRITES.beehive, 58],
  [68, 81, 81, 70],
];

type Tier = { fromLevel: number; layers: readonly Stamp[] };

export const widthOf = (tiles: Tiles) => Math.max(...tiles.map((line) => line.length));

const building = (tiles: Tiles): readonly Stamp[] => [{ x: 0, y: 0, tiles }];

/** Lót nền tối vào hai ô cổng nằm giữa hai hàng cuối. */
const gatehouse = (tiles: Tiles): readonly Stamp[] => [
  { x: widthOf(tiles) / 2 - 1, y: tiles.length - GATE_SHADOW.length, tiles: GATE_SHADOW },
  ...building(tiles),
];

/** Công trình đổi dáng khi lên cấp, xếp từ thấp lên cao. */
export const TIERS: Record<Place, readonly [Tier, ...Tier[]]> = {
  town_hall: [
    { fromLevel: 1, layers: gatehouse(SMALL_CASTLE) },
    { fromLevel: 2, layers: gatehouse(CASTLE) },
    { fromLevel: 4, layers: gatehouse(GRAND_CASTLE) },
  ],
  academy: [
    { fromLevel: 1, layers: building(SCHOOL) },
    { fromLevel: 2, layers: building(COLLEGE) },
    { fromLevel: 4, layers: building(UNIVERSITY) },
  ],
  treasury: [
    { fromLevel: 1, layers: building(STOREHOUSE) },
    { fromLevel: 2, layers: building(BANK) },
    { fromLevel: 4, layers: building(GRAND_BANK) },
  ],
  oracle: [{ fromLevel: 1, layers: building(ORACLE_TOWER) }],
  garden: [{ fromLevel: 1, layers: building(BUG_GARDEN) }],
  boss: [
    {
      fromLevel: 1,
      layers: [
        { x: 0, y: 1, tiles: DEAD_GROUND },
        { x: 0, y: 1, tiles: GRAVES },
        { x: 2, y: 1, tiles: GATE_SHADOW },
        { x: 1, y: 0, tiles: BOSS_GATE },
      ],
    },
  ],
};
