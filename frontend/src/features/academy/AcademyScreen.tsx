import { FocusedHeading } from "../../components/FocusedHeading";
import { Stage } from "../../components/Stage";
import { TEXT } from "./constants";
import { moodOf } from "./mood";
import { NextButton } from "./NextButton";
import { OracleStage } from "./OracleStage";
import { QuestionRound } from "./QuestionRound";
import { useAnswer, useNextQuestion } from "./useAcademy";

export function AcademyScreen() {
  const next = useNextQuestion();
  const answer = useAnswer();
  const question = next.data;

  function loadNext() {
    answer.reset();
    next.mutate();
  }

  return (
    <Stage
      scene={
        <OracleStage
          mood={moodOf({
            isLoading: next.isPending,
            hasQuestion: question !== undefined,
            isCorrect: answer.data?.is_correct,
          })}
        />
      }
    >
      <FocusedHeading>{TEXT.title}</FocusedHeading>
      {question ? <QuestionRound question={question} answer={answer} /> : <p>{TEXT.intro}</p>}
      {next.error && <p role="alert">{next.error.message}</p>}
      {(!question || answer.data) && (
        <NextButton isPending={next.isPending} onClick={loadNext}>
          {question ? TEXT.next : TEXT.start}
        </NextButton>
      )}
    </Stage>
  );
}
