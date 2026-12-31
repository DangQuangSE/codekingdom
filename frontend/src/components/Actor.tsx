import styles from "./Actor.module.css";
import { Sprite } from "./Sprite";
import type { SpriteName } from "./tiles";

/** `x` là tâm, `y` là chân, tính bằng ô của cảnh. */
type Props = { name: SpriteName; x: number; y: number; scale?: number; className?: string };

export function Actor({ name, x, y, scale = 1, className = "" }: Props) {
  const place = { "--x": x, "--y": y, "--scale": scale };
  return (
    <span className={styles.actor} style={place}>
      <Sprite name={name} className={className} />
    </span>
  );
}
