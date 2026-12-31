import { KingdomScene } from "../features/map/KingdomScene";
import { KingdomView } from "../features/map/KingdomView";
import { StartPanel } from "../features/session/StartPanel";
import { TEXT } from "./constants";
import styles from "./TitleScreen.module.css";

export function TitleScreen() {
  return (
    <main className={styles.screen}>
      <KingdomScene>{(layout) => <KingdomView layout={layout} />}</KingdomScene>
      <div className={styles.card}>
        <h1 className={styles.logo}>{TEXT.title}</h1>
        <StartPanel />
      </div>
    </main>
  );
}
