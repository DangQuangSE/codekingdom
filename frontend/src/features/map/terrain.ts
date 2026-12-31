import type { Picture, Stamp, Tiles } from "../../components/TileCanvas";
import type { TileScene } from "../../components/TileMap";
import type { MapLayout, Place, Spot } from "./layouts";
import {
  BLEED,
  FLOWER_CHANCE,
  GRASS,
  HUNDRED,
  PLACES,
  TREE_CHANCE,
  TREE_MARGIN,
  TREES,
  TUFT_CHANCE,
} from "./constants";
import { TIERS, widthOf } from "./prefabs";
import { type Area, contains, roadTileAt } from "./road";

export type PlacedBuilding = { left: number; top: number; picture: Picture };

/** Chân và trục giữa của công trình không xê dịch khi nó lớn lên. */
export function placeBuilding(place: Place, level: number, spot: Spot): PlacedBuilding {
  const picture = pictureOf(place, level);
  return {
    left: spot.center - Math.floor(picture.columns / 2),
    top: spot.bottom - picture.rows,
    picture,
  };
}

function pictureOf(place: Place, level: number): Picture {
  const tiers = TIERS[place];
  const { layers } = [...tiers].reverse().find(({ fromLevel }) => level >= fromLevel) ?? tiers[0];
  return {
    columns: Math.max(...layers.map(({ x, tiles }) => x + widthOf(tiles))),
    rows: Math.max(...layers.map(({ y, tiles }) => y + tiles.length)),
    stamps: layers,
  };
}

/** Mặt đất, đường và cây. Chừa sẵn chỗ cho công trình ở cấp cao nhất. */
export function buildTerrain(layout: MapLayout): TileScene {
  const whole = {
    x: -BLEED,
    y: -BLEED,
    columns: layout.columns + BLEED * 2,
    rows: layout.rows + BLEED * 2,
  };
  const decor = layout.decor.map(({ x, y, tile }) => fill({ x, y, columns: 1, rows: 1 }, () => tile));
  const taken = [...PLACES.map((place) => footprint(place, layout)), ...layout.roads, ...decor.map(({ x, y }) => ({ x, y, columns: 1, rows: 1 }))];
  const stamps = [
    fill(whole, grassAt),
    fill(whole, (x, y) => roadTileAt(layout.roads, x, y)),
    fill(whole, (x, y) => treeAt(x, y, { layout, taken })),
    ...decor,
  ];
  return {
    columns: layout.columns,
    rows: layout.rows,
    bleed: BLEED,
    picture: { columns: whole.columns, rows: whole.rows, stamps: stamps.map(shiftIntoPicture) },
  };
}

function footprint(place: Place, { spots }: MapLayout): Area {
  const { left, top, picture } = placeBuilding(place, Infinity, spots[place]);
  return { x: left, y: top, columns: picture.columns, rows: picture.rows };
}

const shiftIntoPicture = ({ x, y, tiles }: Stamp): Stamp => ({ x: x + BLEED, y: y + BLEED, tiles });

function grassAt(x: number, y: number): number {
  const luck = scatter(x, y);
  if (luck < FLOWER_CHANCE) return GRASS.flowers;
  return luck < TUFT_CHANCE ? GRASS.tufts : GRASS.plain;
}

type Surroundings = { layout: MapLayout; taken: readonly Area[] };

function treeAt(x: number, y: number, { layout, taken }: Surroundings): number | null {
  if (taken.some((area) => isNear(area, x, y))) return null;
  const { columns, rows } = layout;
  const isForest = Math.min(x, y, columns - 1 - x, rows - 1 - y) < TREE_MARGIN;
  const luck = scatter(y + rows, x + columns);
  if (luck >= (isForest ? TREE_CHANCE.forest : TREE_CHANCE.village)) return null;
  return TREES[luck % TREES.length] ?? null;
}

/** Chừa một ô quanh công trình, và thêm một hàng dưới chân để đặt bảng tên. */
function isNear({ x, y, columns, rows }: Area, column: number, row: number): boolean {
  return contains({ x: x - 1, y: y - 1, columns: columns + 2, rows: rows + 3 }, column, row);
}

/** Số từ 0 đến 99, cố định theo tọa độ để bản đồ không đổi mỗi lần vẽ. */
function scatter(x: number, y: number): number {
  const mixed = Math.imul(x + 1, 374_761_393) ^ Math.imul(y + 1, 668_265_263);
  return (Math.imul(mixed ^ (mixed >>> 13), 1_274_126_177) >>> 8) % HUNDRED;
}

function fill(area: Area, tileAt: (x: number, y: number) => number | null): Stamp {
  const tiles: Tiles = Array.from({ length: area.rows }, (_, row) =>
    Array.from({ length: area.columns }, (_, column) => tileAt(area.x + column, area.y + row)),
  );
  return { x: area.x, y: area.y, tiles };
}
