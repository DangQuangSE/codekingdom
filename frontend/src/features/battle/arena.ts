import { planRoom } from "../../components/Room";
import { FURNITURE, SPRITES } from "../../components/tiles";

const { grille, gargoyle, slime } = FURNITURE;
const { tombstone, cross } = SPRITES;

export const ARENA = planRoom({
  columns: 12,
  rows: 7,
  floor: "dirt",
  furniture: [
    { x: -6, y: 0, tiles: [[gargoyle, null, null, slime, null, null, null, null, grille, grille, null, null, null, null, slime, null, null, gargoyle]] },
    { x: -3, y: 3, tiles: [[tombstone, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, cross]] },
    { x: -6, y: 4, tiles: [[cross, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, null, tombstone]] },
    { x: 1, y: 8, tiles: [[tombstone, null, null, cross, null, null, tombstone, null, null, cross]] },
  ],
});

export const KNIGHT_SPOT = { x: 2.4, y: 5.9, scale: 2 } as const;
export const GHOST_SPOT = { x: 9.2, y: 5.9, scale: 3 } as const;
