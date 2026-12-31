import type { Building } from "../../api/client";
import { DECOR } from "./prefabs";
import type { Area } from "./road";

export type Place = Building["name"] | "oracle" | "boss" | "garden";

/** `center` là đường trục, `bottom` là hàng ngay dưới chân công trình. */
export type Spot = { center: number; bottom: number };

export type MapLayout = {
  columns: number;
  rows: number;
  spots: Record<Place, Spot>;
  roads: readonly Area[];
  decor: readonly { x: number; y: number; tile: number }[];
};

export const WIDE_LAYOUT: MapLayout = {
  columns: 28,
  rows: 15,
  spots: {
    town_hall: { center: 14, bottom: 6 },
    academy: { center: 5, bottom: 6 },
    treasury: { center: 23, bottom: 6 },
    garden: { center: 5, bottom: 13 },
    oracle: { center: 10, bottom: 13 },
    boss: { center: 21, bottom: 13 },
  },
  roads: [
    { x: 3, y: 6, columns: 22, rows: 2 },
    { x: 13, y: 6, columns: 2, rows: 9 },
    { x: 3, y: 13, columns: 20, rows: 2 },
  ],
  decor: [
    { x: 8, y: 5, tile: DECOR.logs },
    { x: 19, y: 5, tile: DECOR.cart },
    { x: 16, y: 10, tile: DECOR.well },
    { x: 12, y: 11, tile: DECOR.sprouts },
    { x: 7, y: 11, tile: DECOR.mushrooms },
    { x: 26, y: 10, tile: DECOR.target },
  ],
};

export const TALL_LAYOUT: MapLayout = {
  columns: 13,
  rows: 24,
  spots: {
    town_hall: { center: 6, bottom: 6 },
    academy: { center: 2, bottom: 12 },
    treasury: { center: 10, bottom: 12 },
    oracle: { center: 3, bottom: 18 },
    boss: { center: 10, bottom: 19 },
    garden: { center: 2, bottom: 22 },
  },
  roads: [
    { x: 5, y: 6, columns: 2, rows: 17 },
    { x: 1, y: 12, columns: 11, rows: 2 },
  ],
  decor: [
    { x: 8, y: 21, tile: DECOR.well },
    { x: 10, y: 21, tile: DECOR.cart },
    { x: 1, y: 7, tile: DECOR.logs },
    { x: 11, y: 7, tile: DECOR.mushrooms },
  ],
};
