import type { FormEvent } from "react";
import { useAnswer, useNextQuestion } from "./useAcademy";

export function AcademyPanel() {
  const next = useNextQuestion();
  const answer = useAnswer();
  const question = next.data;
  const result = answer.data;
  const locked = answer.isPending || answer.isSuccess;

  function loadNext() {
    answer.reset();
    next.mutate();
  }

  function submit(value: string) {
    if (question) answer.mutate({ attemptId: question.attempt_id, answer: value });
  }

  function submitTyped(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    submit(String(new FormData(event.currentTarget).get("answer") ?? ""));
  }

  return (
    <section className="panel">
      <h2>Học Viện</h2>
      {question && (
        <article key={question.attempt_id}>
          <p className="meta">
            {question.skill} · {question.difficulty}
          </p>
          <p>{question.prompt}</p>
          {question.code && (
            <pre>
              <code>{question.code}</code>
            </pre>
          )}
          {question.options ? (
            <div className="options">
              {question.options.map((option) => (
                <button key={option} type="button" disabled={locked} onClick={() => submit(option)}>
                  {option}
                </button>
              ))}
            </div>
          ) : (
            <form onSubmit={submitTyped}>
              <label>
                Kết quả in ra
                <textarea name="answer" rows={3} required disabled={locked} />
              </label>
              <button type="submit" disabled={locked}>
                Trả lời
              </button>
            </form>
          )}
        </article>
      )}
      {result && (
        <div role="status" className={result.is_correct ? "result correct" : "result wrong"}>
          <strong>
            {result.is_correct
              ? `Đúng! +${result.gold_earned} vàng, combo ${result.combo}`
              : `Chưa đúng. Đáp án: ${result.correct_answer}`}
          </strong>
          <p>{result.explanation}</p>
        </div>
      )}
      {(next.error ?? answer.error) && (
        <p role="alert">{(next.error ?? answer.error)?.message}</p>
      )}
      {(!question || result) && (
        <button type="button" className="primary" disabled={next.isPending} onClick={loadNext}>
          {question ? "Câu tiếp theo" : "Bắt đầu học"}
        </button>
      )}
    </section>
  );
}
