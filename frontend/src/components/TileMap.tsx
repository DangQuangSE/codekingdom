import type { ReactNode } from "react";
import { type Picture, TileCanvas } from "./TileCanvas";
import styles from "./TileMap.module.css";

/** `picture` rộng hơn vùng chơi `bleed` ô ở mỗi phía, để khung hình nào cũng được phủ kín. */
export type TileScene = { columns: number; rows: number; bleed: number; picture: Picture };

type Props = { scene: TileScene; children?: ReactNode };

/** Vùng chơi luôn nằm trọn trong khung chứa. Thành phần con đặt theo tọa độ ô của vùng chơi. */
export function TileMap({ scene, children }: Props) {
  const size = {
    "--columns": scene.columns,
    "--rows": scene.rows,
    "--bleed": scene.bleed,
  };
  return (
    <div className={styles.frame}>
      <div className={styles.world} style={size}>
        <TileCanvas picture={scene.picture} className={styles.ground} />
        {children}
      </div>
    </div>
  );
}
