import type { ReactNode } from "react";
import { TileMap } from "../../components/TileMap";
import { useMediaQuery } from "../../components/useMediaQuery";
import { TALL_SCREEN, WALKS } from "./constants";
import styles from "./KingdomScene.module.css";
import { type MapLayout, TALL_LAYOUT, WIDE_LAYOUT } from "./layouts";
import { buildTerrain } from "./terrain";
import { Walker } from "./Walker";

const SCENES = {
  wide: { layout: WIDE_LAYOUT, terrain: buildTerrain(WIDE_LAYOUT), walks: WALKS.wide },
  tall: { layout: TALL_LAYOUT, terrain: buildTerrain(TALL_LAYOUT), walks: WALKS.tall },
};

/** Mặt đất, dân làng và bóng mây. Công trình do nơi gọi vẽ lên theo bố cục nhận được. */
export function KingdomScene({ children }: { children: (layout: MapLayout) => ReactNode }) {
  const { layout, terrain, walks } = useMediaQuery(TALL_SCREEN) ? SCENES.tall : SCENES.wide;
  return (
    <TileMap scene={terrain}>
      {children(layout)}
      {walks.map((walk) => (
        <Walker key={walk.sprite} walk={walk} />
      ))}
      <div className={styles.clouds} aria-hidden="true" />
    </TileMap>
  );
}
