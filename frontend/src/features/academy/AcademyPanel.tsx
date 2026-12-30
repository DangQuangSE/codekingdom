import { QuestionRound } from "./QuestionRound";
import { useAnswer, useNextQuestion } from "./useAcademy";

export function AcademyPanel() {
  const next = useNextQuestion();
  const answer = useAnswer();
  const question = next.data;

  function loadNext() {
    answer.reset();
    next.mutate();
  }

  return (
    <section className="panel">
      <h2>Học Viện</h2>
      {question && <QuestionRound question={question} answer={answer} />}
      {next.error && <p role="alert">{next.error.message}</p>}
      {(!question || answer.data) && (
        <button type="button" className="primary" disabled={next.isPending} onClick={loadNext}>
          {question ? "Câu tiếp theo" : "Bắt đầu học"}
        </button>
      )}
    </section>
  );
}
