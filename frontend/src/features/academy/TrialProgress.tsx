import type { Challenge } from "../../api/client";
import { describeProgress } from "./progress";
import styles from "./TrialProgress.module.css";

/** Mỗi ô là một câu của bài thử thách, tô vàng số câu đã đúng. */
export function TrialProgress({ progress }: { progress: Challenge }) {
  const { answered, correct, total } = progress;
  return (
    <div className={styles.progress}>
      <span className={styles.track} aria-hidden="true">
        {Array.from({ length: total }, (_, index) => (
          <span key={index} data-state={stateOf(index, correct, answered)} />
        ))}
      </span>
      <span>{describeProgress(progress)}</span>
    </div>
  );
}

function stateOf(index: number, correct: number, answered: number) {
  if (index < correct) return "right";
  return index < answered ? "wrong" : "open";
}
