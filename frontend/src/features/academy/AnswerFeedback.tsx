import type { AnswerResult } from "../../api/client";
import styles from "./AnswerFeedback.module.css";
import { CoinBurst } from "./CoinBurst";
import { REVIEW_MESSAGES, TEXT } from "./constants";
import { describeReward } from "./reward";

export function AnswerFeedback({ result }: { result: AnswerResult }) {
  const hasReward = result.is_correct && !result.challenge && !result.battle;
  return (
    <div role="status" className={`${styles.feedback} ${result.is_correct ? styles.right : styles.wrong}`}>
      {hasReward && <CoinBurst />}
      <strong className={`pixel ${styles.verdict}`}>{result.is_correct ? TEXT.right : TEXT.wrong}</strong>
      {!result.is_correct && <pre>{result.correct_answer}</pre>}
      {hasReward && <p className={`pixel ${styles.reward}`}>{describeReward(result)}</p>}
      <p>{result.explanation}</p>
      {result.review && <p>{REVIEW_MESSAGES[result.review.status]}</p>}
    </div>
  );
}
