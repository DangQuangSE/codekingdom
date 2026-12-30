import { useEffect, useRef } from "react";
import type { Challenge } from "../../api/client";
import { QuestionRound } from "./QuestionRound";
import { useAnswer, useChallengeTurn } from "./useAcademy";

type Props = { townHallLevel: number; onLeave: () => void };

const NEXT_LABELS: Record<Challenge["status"], string | null> = {
  open: "Câu tiếp theo",
  failed: "Thử lại",
  passed: null,
};

export function ChallengePanel({ townHallLevel, onLeave }: Props) {
  const turn = useChallengeTurn();
  const answer = useAnswer();

  function loadNext() {
    answer.reset();
    turn.mutate(townHallLevel);
  }

  return (
    <section className="panel">
      <FocusedHeading>Thử thách Tòa Thị Chính</FocusedHeading>
      {turn.data ? (
        <>
          <Progress progress={answer.data?.challenge ?? turn.data.progress} />
          <QuestionRound question={turn.data.question} answer={answer} />
        </>
      ) : (
        <Intro />
      )}
      {answer.data?.challenge && <Verdict status={answer.data.challenge.status} />}
      {turn.error && <p role="alert">{turn.error.message}</p>}
      <div className="actions">
        <NextButton
          label={turn.data ? labelAfter(answer.data?.challenge) : "Vào thử thách"}
          isPending={turn.isPending}
          onClick={loadNext}
        />
        <button type="button" className="link" onClick={onLeave}>
          Về Học Viện
        </button>
      </div>
    </section>
  );
}

/** Chưa trả lời thì chưa có nút đi tiếp. */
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

/** Nút mở thử thách nằm ở khung khác, nên phải đưa người chơi (và trình đọc màn hình) tới đây. */
function FocusedHeading({ children }: { children: string }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => heading.current?.focus(), []);
  return (
    <h2 ref={heading} tabIndex={-1}>
      {children}
    </h2>
  );
}

function Intro() {
  return (
    <p>
      Trả lời đúng ít nhất 4 trong 5 câu để nâng cấp. Chỉ trừ vàng khi vượt qua. Trong lúc thử thách
      còn dở, bạn chưa nâng được công trình khác.
    </p>
  );
}

function Progress({ progress }: { progress: Challenge }) {
  return (
    <p className="meta">
      Đã trả lời {progress.answered}/{progress.total} câu, đúng {progress.correct}. Cần đúng{" "}
      {progress.pass_mark}.
    </p>
  );
}

const VERDICTS: Record<Challenge["status"], string | null> = {
  open: null,
  passed: "Vượt qua thử thách! Tòa Thị Chính đã lên cấp.",
  failed: "Chưa đủ câu đúng. Bạn không mất vàng và có thể thử lại ngay.",
};

function Verdict({ status }: { status: Challenge["status"] }) {
  const message = VERDICTS[status];
  if (message === null) return null;
  return (
    <p role="status">
      <strong>{message}</strong>
    </p>
  );
}
