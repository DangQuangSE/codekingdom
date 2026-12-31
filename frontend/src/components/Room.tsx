import type { ReactNode } from "react";
import styles from "./Room.module.css";
import type { Stamp } from "./TileCanvas";
import { TileMap, type TileScene } from "./TileMap";
import { ROOM } from "./tiles";

type RoomPlan = {
  columns: number;
  rows: number;
  floor: keyof typeof ROOM.floors;
  furniture: readonly Stamp[];
};

/** Căn phòng có tường gạch ở trên, sàn ở dưới. Gọi một lần cho mỗi phòng, ngoài component. */
export function planRoom({ columns, rows, floor, furniture }: RoomPlan): TileScene {
  const { bleed, wallRows } = ROOM;
  const width = columns + bleed * 2;
  const height = rows + bleed * 2;
  const shell = Array.from({ length: height }, (_, y) =>
    Array.from({ length: width }, (_, x) => shellTile(x, y - bleed - wallRows, floor)),
  );
  return {
    columns,
    rows,
    bleed,
    picture: {
      columns: width,
      rows: height,
      stamps: [
        { x: 0, y: 0, tiles: shell },
        ...furniture.map(({ x, y, tiles }) => ({ x: x + bleed, y: y + bleed, tiles })),
      ],
    },
  };
}

/** `depth` âm là tường, 0 là hàng sàn sát tường, có bóng đổ. */
function shellTile(x: number, depth: number, floor: RoomPlan["floor"]): number {
  const isRare = (x * ROOM.rareStep + depth) % ROOM.rareEvery === 0;
  if (depth < 0) return isRare ? ROOM.wall.rare : ROOM.wall.common;
  const { common, rare, shadow } = ROOM.floors[floor];
  if (depth === 0) return shadow;
  return isRare ? rare : common;
}

type RoomProps = { scene: TileScene; className: string | undefined; children?: ReactNode };

export function Room({ scene, className, children }: RoomProps) {
  return (
    <div className={`${styles.room} ${className ?? ""}`}>
      <TileMap scene={scene}>{children}</TileMap>
    </div>
  );
}
