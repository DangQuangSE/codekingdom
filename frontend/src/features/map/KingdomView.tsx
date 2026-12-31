import { TileCanvas } from "../../components/TileCanvas";
import { PLACES, VIEW_LEVEL } from "./constants";
import styles from "./KingdomView.module.css";
import type { MapLayout } from "./layouts";
import { placeBuilding } from "./terrain";

/** Vương quốc thời hưng thịnh, chỉ để ngắm. */
export function KingdomView({ layout }: { layout: MapLayout }) {
  return PLACES.map((place) => {
    const { left, top, picture } = placeBuilding(place, VIEW_LEVEL, layout.spots[place]);
    const position = {
      "--left": left,
      "--top": top,
      "--wide": picture.columns,
      "--high": picture.rows,
    };
    return (
      <div key={place} className={styles.building} style={position}>
        <TileCanvas picture={picture} className={styles.picture} />
      </div>
    );
  });
}
