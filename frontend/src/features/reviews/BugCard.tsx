import type { Review } from "../../api/client";
import { DIFFICULTY_NAMES, SKILL_NAMES } from "../../api/labels";
import { Sprite } from "../../components/Sprite";
import styles from "./BugCard.module.css";
import { BUG_SPRITES, MESSAGES, TEXT } from "./constants";
import { describeDue } from "./schedule";

/** Một bug trong sổ, kèm số lần đã ôn đúng trên tổng số lần cần để vá. */
export function BugCard({ review, total }: { review: Review; total: number }) {
  return (
    <li className={styles.card} data-due={review.is_due}>
      <div className={styles.head}>
        <Sprite name={BUG_SPRITES[review.difficulty]} />
        <div>
          <h3>{SKILL_NAMES[review.skill]}</h3>
          <p className={`pixel ${styles.due}`}>
            {DIFFICULTY_NAMES[review.difficulty]} · {describeDue(review)}
          </p>
        </div>
      </div>
      <span className={styles.pips} role="img" aria-label={MESSAGES.passed(review.passed, total)}>
        {Array.from({ length: total }, (_, index) => (
          <span key={index} data-filled={index < review.passed} />
        ))}
      </span>
      <details>
        <summary>{TEXT.showPrompt}</summary>
        <p>{review.prompt}</p>
        {review.code && (
          <pre>
            <code>{review.code}</code>
          </pre>
        )}
      </details>
    </li>
  );
}
