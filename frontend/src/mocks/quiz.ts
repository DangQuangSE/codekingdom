import { http, HttpResponse } from "msw";
import type { AnswerResult, Challenge, Question } from "../api/client";
import { isBattleOpen, recordBattleAnswer } from "./battle";
import { BATTLE, CHALLENGE, MOCK_REWARD } from "./constants";
import { kingdom, type MockQuestion, questions } from "./data";
import { findBuilding, payAndLevelUp, upgradeRefusal } from "./kingdom";
import { refuse } from "./refuse";
import { openReview } from "./reviews";

const NO_REWARD = { gold_earned: 0, gold_lost: 0, knowledge_earned: 0 };

let asked = 0;
let challenge: Challenge | null = null;
const attempts = new Map<string, { source: MockQuestion; context: Question["context"] }>();

function ask(context: Question["context"]): Question {
  const source = questions[asked++ % questions.length] ?? questions[0];
  if (!source) throw new Error("NO_QUESTIONS");
  const attemptId = crypto.randomUUID();
  attempts.set(attemptId, { source, context });
  return { ...source.question, attempt_id: attemptId, context };
}

function advanceChallenge(progress: Challenge, isCorrect: boolean): Challenge {
  const answered = progress.answered + 1;
  const correct = progress.correct + (isCorrect ? 1 : 0);
  if (answered < progress.total) return { ...progress, answered, correct };
  const isPassed = correct >= progress.pass_mark;
  const townHall = findBuilding("town_hall");
  if (isPassed && townHall) payAndLevelUp(townHall);
  kingdom.has_open_challenge = false;
  return { ...progress, answered, correct, status: isPassed ? "passed" : "failed" };
}

function rewardLearning(isCorrect: boolean) {
  kingdom.combo = isCorrect ? kingdom.combo + 1 : 0;
  if (!isCorrect) return NO_REWARD;
  kingdom.knowledge_points += 1;
  return { ...NO_REWARD, ...MOCK_REWARD };
}

function answerAttempt(attemptId: string, answer: string): AnswerResult | null {
  const attempt = attempts.get(attemptId);
  if (!attempt) return null;
  attempts.delete(attemptId);
  const { source, context } = attempt;
  const isCorrect = answer.trim() === source.answer;
  return {
    is_correct: isCorrect,
    correct_answer: source.answer,
    explanation: source.explanation,
    ...NO_REWARD,
    ...settle(context, source.question, isCorrect),
    combo: kingdom.combo,
  };
}

function settle(context: Question["context"], question: Question, isCorrect: boolean) {
  const review = isCorrect || context === "boss" ? null : openReview(question);
  const outcome = { challenge: null, battle: null, review };
  if (context === "boss") return { ...outcome, ...settleBattle(question, isCorrect) };
  if (context !== "challenge") return { ...outcome, ...rewardLearning(isCorrect) };
  if (challenge) challenge = advanceChallenge(challenge, isCorrect);
  return { ...outcome, challenge };
}

function settleBattle(question: Question, isCorrect: boolean) {
  const battle = recordBattleAnswer(question, isCorrect);
  if (battle?.status !== "won") return { battle };
  kingdom.knowledge_points += BATTLE.reward.knowledge_earned;
  return { battle, ...BATTLE.reward };
}

export const quizHandlers = [
  http.post("/api/questions/next", () => HttpResponse.json(ask("learn"))),
  http.post("/api/challenges", () => {
    if (challenge?.status !== "open") {
      const townHall = findBuilding("town_hall");
      const refusal = townHall && upgradeRefusal(townHall);
      if (refusal) return refusal;
      challenge = { status: "open", answered: 0, correct: 0, ...CHALLENGE };
      kingdom.has_open_challenge = true;
    }
    return HttpResponse.json({ progress: challenge, question: ask("challenge") });
  }),
  http.post("/api/battles/:id/questions/next", () =>
    isBattleOpen() ? HttpResponse.json(ask("boss")) : refuse("BATTLE_OVER"),
  ),
  http.post("/api/attempts/:id/report", () => new HttpResponse(null, { status: 204 })),
  http.post("/api/attempts/:id/answer", async ({ params, request }) => {
    const { answer } = (await request.json()) as { answer: string };
    const result = answerAttempt(String(params.id), answer);
    return result
      ? HttpResponse.json(result)
      : refuse("ATTEMPT_NOT_FOUND");
  }),
];
