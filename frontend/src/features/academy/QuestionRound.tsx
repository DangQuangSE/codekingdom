import type { Question } from "../../api/client";
import { AnswerFeedback } from "./AnswerFeedback";
import { QuestionCard } from "./QuestionCard";
import { ReportForm } from "./ReportForm";
import type { useAnswer } from "./useAcademy";

type Props = { question: Question; answer: ReturnType<typeof useAnswer> };

/** Một câu hỏi cùng phần chấm của nó. */
export function QuestionRound({ question, answer }: Props) {
  return (
    <>
      <QuestionCard
        key={question.attempt_id}
        question={question}
        locked={answer.isPending || answer.isSuccess}
        onAnswer={(value) => answer.mutate({ attemptId: question.attempt_id, answer: value })}
      />
      {answer.data && <AnswerFeedback result={answer.data} />}
      <ReportForm key={`report-${question.attempt_id}`} attemptId={question.attempt_id} />
      {answer.error && <p role="alert">{answer.error.message}</p>}
    </>
  );
}
