import type { AnswerResult } from "../../api/client";
import { REVIEW_MESSAGES, TEXT } from "./constants";
import { describeReward } from "./reward";

export function AnswerFeedback({ result }: { result: AnswerResult }) {
  return (
    <div role="status" className={result.is_correct ? "result correct" : "result wrong"}>
      <strong>{result.is_correct ? TEXT.right : TEXT.wrong}</strong>
      {!result.is_correct && <pre>{result.correct_answer}</pre>}
      {result.is_correct && !result.challenge && !result.battle && <p>{describeReward(result)}</p>}
      <p>{result.explanation}</p>
      {result.review && <p>{REVIEW_MESSAGES[result.review.status]}</p>}
    </div>
  );
}
