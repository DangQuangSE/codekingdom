import { http, HttpResponse } from "msw";
import type { AnswerResult, Challenge, Question } from "../api/client";
import { CHALLENGE, MOCK_REWARD } from "./constants";
import { kingdom, type MockQuestion, questions } from "./data";
import { findBuilding, payAndLevelUp, upgradeRefusal } from "./kingdom";
import { refuse } from "./refuse";
import { openReview } from "./reviews";

const NO_REWARD = { gold_earned: 0, gold_lost: 0, knowledge_earned: 0 };

let asked = 0;
let challenge: Challenge | null = null;
const attempts = new Map<string, { source: MockQuestion; isChallenge: boolean }>();

function ask(isChallenge: boolean): Question {
  const source = questions[asked++ % questions.length] ?? questions[0];
  if (!source) throw new Error("NO_QUESTIONS");
  const attemptId = crypto.randomUUID();
  attempts.set(attemptId, { source, isChallenge });
  return { ...source.question, attempt_id: attemptId, context: isChallenge ? "challenge" : "learn" };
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
  const { source, isChallenge } = attempt;
  const isCorrect = answer.trim() === source.answer;
  if (isChallenge && challenge) challenge = advanceChallenge(challenge, isCorrect);
  return {
    is_correct: isCorrect,
    correct_answer: source.answer,
    explanation: source.explanation,
    ...(isChallenge ? NO_REWARD : rewardLearning(isCorrect)),
    combo: kingdom.combo,
    challenge: isChallenge ? challenge : null,
    review: isCorrect ? null : openReview(source.question),
  };
}

export const quizHandlers = [
  http.post("/api/questions/next", () => HttpResponse.json(ask(false))),
  http.post("/api/challenges", () => {
    if (challenge?.status !== "open") {
      const townHall = findBuilding("town_hall");
      const refusal = townHall && upgradeRefusal(townHall);
      if (refusal) return refusal;
      challenge = { status: "open", answered: 0, correct: 0, ...CHALLENGE };
      kingdom.has_open_challenge = true;
    }
    return HttpResponse.json({ progress: challenge, question: ask(true) });
  }),
  http.post("/api/attempts/:id/report", () => new HttpResponse(null, { status: 204 })),
  http.post("/api/attempts/:id/answer", async ({ params, request }) => {
    const { answer } = (await request.json()) as { answer: string };
    const result = answerAttempt(String(params.id), answer);
    return result
      ? HttpResponse.json(result)
      : refuse("ATTEMPT_NOT_FOUND");
  }),
];
