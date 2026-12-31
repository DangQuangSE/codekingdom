import type { CSSProperties } from "react";
import styles from "./Sprite.module.css";
import { SPRITES, type SpriteName, TILE_SHEET } from "./tiles";

/** Một ô hình trang trí. Kích thước lấy từ `--size`, mặc định bằng một ô bản đồ. */
export function Sprite({ name, className = "" }: { name: SpriteName; className?: string }) {
  const tile = SPRITES[name];
  const column = tile % TILE_SHEET.columns;
  const row = Math.floor(tile / TILE_SHEET.columns);
  const position = {
    backgroundImage: `url(${TILE_SHEET.url})`,
    backgroundSize: `${TILE_SHEET.columns * 100}% ${TILE_SHEET.rows * 100}%`,
    backgroundPosition: `${(column / (TILE_SHEET.columns - 1)) * 100}% ${(row / (TILE_SHEET.rows - 1)) * 100}%`,
  } satisfies CSSProperties;
  return <span className={`${styles.sprite} ${className}`} style={position} aria-hidden="true" />;
}
