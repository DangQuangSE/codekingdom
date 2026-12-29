import { AnswerFeedback } from "./AnswerFeedback";
import { QuestionCard } from "./QuestionCard";
import { useAnswer, useNextQuestion } from "./useAcademy";

export function AcademyPanel() {
  const next = useNextQuestion();
  const answer = useAnswer();
  const question = next.data;
  const error = next.error ?? answer.error;

  function loadNext() {
    answer.reset();
    next.mutate();
  }

  return (
    <section className="panel">
      <h2>Học Viện</h2>
      {question && (
        <QuestionCard
          key={question.attempt_id}
          question={question}
          locked={answer.isPending || answer.isSuccess}
          onAnswer={(value) => answer.mutate({ attemptId: question.attempt_id, answer: value })}
        />
      )}
      {answer.data && <AnswerFeedback result={answer.data} />}
      {error && <p role="alert">{error.message}</p>}
      {(!question || answer.data) && (
        <button type="button" className="primary" disabled={next.isPending} onClick={loadNext}>
          {question ? "Câu tiếp theo" : "Bắt đầu học"}
        </button>
      )}
    </section>
  );
}
