"use client";

import Link from "next/link";
import { FocusedHeading } from "../components/FocusedHeading";
import { Stage } from "../components/Stage";
import { NextButton } from "../features/academy/NextButton";
import { QuestionRound } from "../features/academy/QuestionRound";
import { BattleArena } from "../features/battle/BattleArena";
import { BattleResult } from "../features/battle/BattleResult";
import { TEXT } from "../features/battle/constants";
import { ROUTES } from "./constants";
import { useFight } from "./useFight";

export function BattleScreen() {
  const fight = useFight();
  const { battle, question, answer } = fight;
  const isOpen = battle?.status === "open";

  return (
    <Stage scene={<BattleArena battle={battle} />}>
      <FocusedHeading>{TEXT.title}</FocusedHeading>
      {!battle && <p>{TEXT.rules}</p>}
      {question && (isOpen || answer.data) && (
        <QuestionRound question={question} answer={answer} />
      )}
      {battle && !isOpen && <BattleResult battle={battle} lastAnswer={answer.data} />}
      {fight.error && <p role="alert">{fight.error.message}</p>}
      <div className="actions">
        <MainButton fight={fight} />
        <Link className="button link" href={ROUTES.kingdom}>
          {TEXT.leave}
        </Link>
      </div>
      {isOpen && <p className="meta">{TEXT.leaveHint}</p>}
    </Stage>
  );
}

function MainButton({ fight }: { fight: ReturnType<typeof useFight> }) {
  const { battle, question, answer, isPending } = fight;
  if (battle?.status !== "open") {
    return (
      <NextButton isPending={isPending} onClick={fight.begin}>
        {battle ? TEXT.retry : TEXT.start}
      </NextButton>
    );
  }
  if (question && !answer.isSuccess) return null;
  return (
    <NextButton isPending={isPending} onClick={() => fight.askNext(battle.id)}>
      {TEXT.next}
    </NextButton>
  );
}
