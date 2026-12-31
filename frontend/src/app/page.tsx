import { TEXT } from "./constants";
import { GameScreen } from "./GameScreen";

export default function Page() {
  return (
    <main>
      <h1>{TEXT.title}</h1>
      <GameScreen />
    </main>
  );
}
