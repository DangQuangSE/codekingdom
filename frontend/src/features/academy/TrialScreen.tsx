import { FocusedHeading } from "../../components/FocusedHeading";
import { Stage } from "../../components/Stage";
import { TEXT } from "./constants";
import { NextButton } from "./NextButton";
import { OracleStage } from "./OracleStage";
import { QuestionRound } from "./QuestionRound";
import { TrialProgress } from "./TrialProgress";
import { useTrial } from "./useTrial";

type Props = { townHallLevel: number; onLeave: () => void };

export function TrialScreen({ townHallLevel, onLeave }: Props) {
  const trial = useTrial(townHallLevel);
  return (
    <Stage scene={<OracleStage mood={trial.mood} />}>
      <FocusedHeading>{TEXT.challengeTitle}</FocusedHeading>
      {trial.progress ? (
        <TrialProgress progress={trial.progress} />
      ) : (
        <p>{TEXT.challengeIntro}</p>
      )}
      {trial.question && <QuestionRound question={trial.question} answer={trial.answer} />}
      {trial.verdict && (
        <p role="status" className="pixel verdict">
          {trial.verdict}
        </p>
      )}
      {trial.error && <p role="alert">{trial.error.message}</p>}
      <div className="actions">
        {trial.nextLabel && (
          <NextButton isPending={trial.isPending} onClick={trial.askNext}>
            {trial.nextLabel}
          </NextButton>
        )}
        <button type="button" className={trial.nextLabel ? "link" : "primary"} onClick={onLeave}>
          {TEXT.leaveChallenge}
        </button>
      </div>
    </Stage>
  );
}
