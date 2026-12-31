import { Sprite } from "../../components/Sprite";
import styles from "./CoinBurst.module.css";
import { COIN_PATHS } from "./constants";

/** Vài đồng vàng bung lên khi trả lời đúng. */
export function CoinBurst() {
  return (
    <span className={styles.burst} aria-hidden="true">
      {COIN_PATHS.map(([x, y]) => (
        <span key={x} className={styles.coin} style={{ "--x": `${x}rem`, "--y": `${y}rem` }}>
          <Sprite name="coin" />
        </span>
      ))}
    </span>
  );
}
