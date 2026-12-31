import type { Question } from "../../api/client";
import { AnswerFeedback } from "./AnswerFeedback";
import { QuestionCard } from "./QuestionCard";
import { ReportForm } from "./ReportForm";
import type { useAnswer } from "./useAcademy";

type Props = { question: Question; answer: ReturnType<typeof useAnswer> };

export function QuestionRound({ question, answer }: Props) {
  // Gửi lỗi thì mở lại đáp án để người chơi thử lần nữa.
  const reply =
    answer.variables && !answer.isError
      ? { answer: answer.variables.answer, result: answer.data }
      : undefined;
  return (
    <>
      <QuestionCard
        key={question.attempt_id}
        question={question}
        reply={reply}
        onAnswer={(value) => answer.mutate({ attemptId: question.attempt_id, answer: value })}
      />
      {answer.error && <p role="alert">{answer.error.message}</p>}
      {answer.data && <AnswerFeedback result={answer.data} />}
      <ReportForm key={`report-${question.attempt_id}`} attemptId={question.attempt_id} />
    </>
  );
}
