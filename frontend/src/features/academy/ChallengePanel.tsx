import { useEffect, useRef } from "react";
import type { Challenge } from "../../api/client";
import { NEXT_LABELS, TEXT, VERDICTS } from "./constants";
import { describeProgress } from "./progress";
import { QuestionRound } from "./QuestionRound";
import { useAnswer, useChallengeTurn } from "./useAcademy";

type Props = { townHallLevel: number; onLeave: () => void };

export function ChallengePanel({ townHallLevel, onLeave }: Props) {
  const turn = useChallengeTurn();
  const answer = useAnswer();

  function loadNext() {
    answer.reset();
    turn.mutate(townHallLevel);
  }

  return (
    <section className="panel">
      <FocusedHeading>{TEXT.challengeTitle}</FocusedHeading>
      {turn.data ? (
        <>
          <Progress progress={answer.data?.challenge ?? turn.data.progress} />
          <QuestionRound question={turn.data.question} answer={answer} />
        </>
      ) : (
        <p>{TEXT.challengeIntro}</p>
      )}
      {answer.data?.challenge && <Verdict status={answer.data.challenge.status} />}
      {turn.error && <p role="alert">{turn.error.message}</p>}
      <div className="actions">
        <NextButton
          label={turn.data ? labelAfter(answer.data?.challenge) : TEXT.startChallenge}
          isPending={turn.isPending}
          onClick={loadNext}
        />
        <button type="button" className="link" onClick={onLeave}>
          {TEXT.leaveChallenge}
        </button>
      </div>
    </section>
  );
}

function labelAfter(progress: Challenge | null | undefined): string | null {
  return progress ? NEXT_LABELS[progress.status] : null;
}

type NextButtonProps = { label: string | null; isPending: boolean; onClick: () => void };

function NextButton({ label, isPending, onClick }: NextButtonProps) {
  if (label === null) return null;
  return (
    <button type="button" className="primary" disabled={isPending} onClick={onClick}>
      {label}
    </button>
  );
}

function FocusedHeading({ children }: { children: string }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);
  return (
    <h2 ref={heading} tabIndex={-1}>
      {children}
    </h2>
  );
}

function Progress({ progress }: { progress: Challenge }) {
  return (
    <p className="meta">{describeProgress(progress)}</p>
  );
}

function Verdict({ status }: { status: Challenge["status"] }) {
  const message = VERDICTS[status];
  if (message === null) return null;
  return (
    <p role="status">
      <strong>{message}</strong>
    </p>
  );
}
