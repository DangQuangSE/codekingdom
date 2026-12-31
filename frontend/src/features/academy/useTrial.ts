import type { Challenge } from "../../api/client";
import { NEXT_LABELS, TEXT, VERDICTS } from "./constants";
import { moodOf } from "./mood";
import { useAnswer, useChallengeTurn } from "./useAcademy";

/** Diễn biến của bài thử thách nâng Tòa Thị Chính. */
export function useTrial(townHallLevel: number) {
  const turn = useChallengeTurn();
  const answer = useAnswer();
  const graded = answer.data?.challenge;

  return {
    question: turn.data?.question,
    answer,
    progress: graded ?? turn.data?.progress,
    verdict: graded ? VERDICTS[graded.status] : null,
    nextLabel: turn.data ? labelAfter(graded) : TEXT.startChallenge,
    mood: moodOf({
      isLoading: turn.isPending,
      hasQuestion: turn.data !== undefined,
      isCorrect: answer.data?.is_correct,
    }),
    error: turn.error,
    isPending: turn.isPending,
    askNext() {
      answer.reset();
      turn.mutate(townHallLevel);
    },
  };
}

function labelAfter(graded: Challenge | null | undefined): string | null {
  return graded ? NEXT_LABELS[graded.status] : null;
}
