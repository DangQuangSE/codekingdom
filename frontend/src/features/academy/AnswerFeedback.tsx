import type { AnswerResult } from "../../api/client";

export function AnswerFeedback({ result }: { result: AnswerResult }) {
  return (
    <div role="status" className={result.is_correct ? "result correct" : "result wrong"}>
      <strong>
        {result.is_correct
          ? `Đúng! +${result.gold_earned} vàng, combo ${result.combo}`
          : `Chưa đúng. Đáp án: ${result.correct_answer}`}
      </strong>
      <p>{result.explanation}</p>
    </div>
  );
}
