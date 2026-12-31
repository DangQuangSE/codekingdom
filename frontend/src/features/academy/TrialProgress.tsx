import type { Challenge } from "../../api/client";
import { describeProgress, slotState } from "./progress";
import styles from "./TrialProgress.module.css";

/** Mỗi ô là một câu của bài thử thách, tô vàng số câu đã đúng. */
export function TrialProgress({ progress }: { progress: Challenge }) {
  return (
    <div className={styles.progress}>
      <span className={styles.track} aria-hidden="true">
        {Array.from({ length: progress.total }, (_, index) => (
          <span key={index} data-state={slotState(index, progress)} />
        ))}
      </span>
      <span>{describeProgress(progress)}</span>
    </div>
  );
}
