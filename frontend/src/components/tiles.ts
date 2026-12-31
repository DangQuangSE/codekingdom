/** Bộ hình có 12 ô mỗi hàng. Hàng 0-10 là Tiny Town, từ hàng 11 là Tiny Dungeon. */
export const TILE_SHEET = { url: "/art/tiles.png", size: 16, columns: 12, rows: 22 } as const;

const DUNGEON_START = 132;

/** Số ô trong bộ Tiny Dungeon. */
export const dungeon = (tile: number) => DUNGEON_START + tile;

export const ROOM = {
  wall: { common: dungeon(40), rare: dungeon(14) },
  floors: {
    wood: { common: dungeon(48), rare: dungeon(49), shadow: dungeon(50) },
    dirt: { common: dungeon(0), rare: dungeon(24), shadow: dungeon(0) },
  },
  wallRows: 2,
  bleed: 20,
  /** Ô lạ rải theo đường chéo để tường và sàn bớt đều. */
  rareStep: 5,
  rareEvery: 13,
} as const;

export const FURNITURE = {
  grille: dungeon(28),
  gargoyle: dungeon(19),
  slime: dungeon(20),
  shelf: dungeon(63),
  table: dungeon(72),
} as const;

export const SPRITES = {
  wizard: dungeon(84),
  farmer: dungeon(85),
  elder: dungeon(86),
  villager: dungeon(88),
  knight: dungeon(96),
  squire: dungeon(98),
  princess: dungeon(99),
  ranger: dungeon(112),
  ghost: dungeon(121),
  bat: dungeon(120),
  spider: dungeon(122),
  closedChest: dungeon(89),
  goldChest: dungeon(91),
  sword: dungeon(104),
  emptyPotion: dungeon(113),
  greenPotion: dungeon(114),
  redPotion: dungeon(115),
  potion: dungeon(116),
  staff: dungeon(130),
  banner: dungeon(29),
  tombstone: dungeon(65),
  cross: dungeon(64),
  coin: 93,
  beehive: 94,
  sign: 83,
} as const;

export type SpriteName = keyof typeof SPRITES;
