import { useAnswer } from "../features/academy/useAcademy";
import { useBattle, useBattleQuestion, useStartBattle } from "../features/battle/useBattle";

/** Nối trận Boss với phần trả lời câu hỏi, vì hai feature không biết nhau. */
export function useFight() {
  const start = useStartBattle();
  const question = useBattleQuestion();
  const answer = useAnswer();
  const battle = useBattle(start.data?.id);

  function askNext(battleId: string) {
    answer.reset();
    question.mutate(battleId);
  }

  function begin() {
    question.reset();
    answer.reset();
    start.mutate(undefined, { onSuccess: ({ id }) => askNext(id) });
  }

  return {
    battle: battle.data,
    question: question.data,
    answer,
    error: start.error ?? battle.error ?? question.error,
    isPending: start.isPending || question.isPending,
    begin,
    askNext,
  };
}
