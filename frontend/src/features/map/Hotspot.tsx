import { Sprite } from "../../components/Sprite";
import { TileCanvas } from "../../components/TileCanvas";
import { MESSAGES, PLACE_NAMES, TEXT } from "./constants";
import styles from "./Hotspot.module.css";
import type { Place } from "./layouts";
import type { PlacedBuilding } from "./terrain";

/** Điều cần báo cho người chơi trên bảng tên của một nơi. */
export type Sign = { level?: number; dueCount?: number; canUpgrade?: boolean };

type Props = { place: Place; sign: Sign; building: PlacedBuilding; onVisit: () => void };

export function Hotspot({ place, sign, building, onVisit }: Props) {
  const { left, top, picture } = building;
  const position = {
    "--left": left,
    "--top": top,
    "--wide": picture.columns,
    "--high": picture.rows,
    zIndex: top + picture.rows,
  };
  return (
    <button type="button" className={styles.hotspot} style={position} onClick={onVisit}>
      {/* Đổi key khi lên cấp để công trình dựng lại từ đầu, kèm hiệu ứng. */}
      <span key={sign.level} className={styles.building}>
        <TileCanvas picture={picture} className={styles.picture} />
        <Resident place={place} />
      </span>
      <SignPost name={PLACE_NAMES[place]} sign={sign} />
    </button>
  );
}

function Resident({ place }: { place: Place }) {
  if (place === "boss") return <Sprite name="ghost" className={styles.ghost} />;
  if (place === "oracle") return <Sprite name="wizard" className={styles.oracle} />;
  if (place === "academy") return <span className={styles.smoke} />;
  return null;
}

function SignPost({ name, sign: { level, dueCount = 0, canUpgrade } }: { name: string; sign: Sign }) {
  return (
    <span className={styles.sign}>
      <span>{name}</span>
      {level !== undefined && (
        <span className={styles.level}>
          {TEXT.level} {level}
        </span>
      )}
      {canUpgrade && (
        <span className={`${styles.marker} ${styles.upgrade}`} role="img" aria-label={TEXT.upgradable}>
          ▲
        </span>
      )}
      {dueCount > 0 && (
        <span className={styles.marker} role="img" aria-label={MESSAGES.due(dueCount)}>
          {dueCount}
        </span>
      )}
    </span>
  );
}
