import type { AnswerResult, Battle } from "../api/client";
import { FocusedHeading } from "../components/FocusedHeading";
import { QuestionRound } from "../features/academy/QuestionRound";
import { BattleResult } from "../features/battle/BattleResult";
import { BattleStatus } from "../features/battle/BattleStatus";
import { TEXT } from "../features/battle/constants";
import { useFight } from "./useFight";

export function BattlePanel({ onLeave }: { onLeave: () => void }) {
  const fight = useFight();
  const { battle, question, answer } = fight;
  const isOpen = battle?.status === "open";

  return (
    <section className="panel">
      <FocusedHeading>{TEXT.title}</FocusedHeading>
      <BattleOverview battle={battle} lastAnswer={answer.data} />
      {question && (isOpen || answer.data) && <QuestionRound question={question} answer={answer} />}
      {fight.error && <p role="alert">{fight.error.message}</p>}
      <div className="actions">
        <MainButton fight={fight} />
        <button type="button" className="link" onClick={onLeave}>
          {TEXT.leave}
        </button>
      </div>
      {isOpen && <p className="meta">{TEXT.leaveHint}</p>}
    </section>
  );
}

type OverviewProps = { battle: Battle | undefined; lastAnswer: AnswerResult | undefined };

function BattleOverview({ battle, lastAnswer }: OverviewProps) {
  if (!battle) return <p>{TEXT.rules}</p>;
  return (
    <>
      <BattleStatus battle={battle} />
      {battle.status !== "open" && <BattleResult battle={battle} lastAnswer={lastAnswer} />}
    </>
  );
}

function MainButton({ fight }: { fight: ReturnType<typeof useFight> }) {
  const { battle, question, answer, isPending } = fight;
  if (battle?.status !== "open") {
    return (
      <button type="button" className="primary" disabled={isPending} onClick={fight.begin}>
        {battle ? TEXT.retry : TEXT.start}
      </button>
    );
  }
  if (question && !answer.isSuccess) return null;
  return (
    <button
      type="button"
      className="primary"
      disabled={isPending}
      onClick={() => fight.askNext(battle.id)}
    >
      {TEXT.next}
    </button>
  );
}
