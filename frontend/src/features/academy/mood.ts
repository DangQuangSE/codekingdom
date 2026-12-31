export type Mood = "greeting" | "thinking" | "asking" | "right" | "wrong";

type Round = { isLoading: boolean; hasQuestion: boolean; isCorrect: boolean | undefined };

export function moodOf({ isLoading, hasQuestion, isCorrect }: Round): Mood {
  if (isLoading) return "thinking";
  if (isCorrect !== undefined) return isCorrect ? "right" : "wrong";
  return hasQuestion ? "asking" : "greeting";
}
