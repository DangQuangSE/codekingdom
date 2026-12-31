import { Sprite } from "../../components/Sprite";
import type { Walk } from "./constants";
import styles from "./Walker.module.css";

export function Walker({ walk: { sprite, from, to, seconds } }: { walk: Walk }) {
  const route = {
    "--from-x": from[0],
    "--from-y": from[1],
    "--to-x": to[0],
    "--to-y": to[1],
    "--facing": to[0] < from[0] ? -1 : 1,
    "--seconds": `${seconds}s`,
    // Đi sau bảng tên treo ngay dưới chân công trình.
    zIndex: Math.floor(Math.max(from[1], to[1])) - 1,
  };
  return (
    <span className={styles.walker} style={route} aria-hidden="true">
      <span className={styles.body}>
        <Sprite name={sprite} />
      </span>
    </span>
  );
}
