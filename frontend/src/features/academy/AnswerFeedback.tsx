import type { AnswerResult } from "../../api/client";
import { describeReward } from "./reward";

export function AnswerFeedback({ result }: { result: AnswerResult }) {
  return (
    <div role="status" className={result.is_correct ? "result correct" : "result wrong"}>
      <strong>{result.is_correct ? "Đúng!" : "Chưa đúng. Đáp án là:"}</strong>
      {result.is_correct ? <p>{describeReward(result)}</p> : <pre>{result.correct_answer}</pre>}
      <p>{result.explanation}</p>
    </div>
  );
}
