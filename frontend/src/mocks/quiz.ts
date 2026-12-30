import { http, HttpResponse } from "msw";
import type { AnswerResult, Challenge, Question } from "../api/client";
import { findBuilding, kingdom, payAndLevelUp, upgradeRefusal } from "./kingdom";
import { refuse } from "./refuse";
import { openReview } from "./reviews";

type MockQuestion = { question: Question; answer: string; explanation: string };

const questions: MockQuestion[] = [
  {
    question: {
      attempt_id: "00000000-0000-4000-8000-000000000001",
      context: "learn",
      skill: "python_types",
      kind: "output",
      difficulty: "EASY",
      prompt: "Đoạn code này in ra gì?",
      code: "a = [1, 2]\nb = a\nb.append(3)\nprint(a)",
      options: ["[1, 2]", "[1, 2, 3]", "[3]", "Báo lỗi"],
    },
    answer: "[1, 2, 3]",
    explanation: "a và b cùng trỏ tới một list, nên thêm vào b cũng là thêm vào a.",
  },
  {
    question: {
      attempt_id: "00000000-0000-4000-8000-000000000002",
      context: "learn",
      skill: "python_functions",
      kind: "output",
      difficulty: "MEDIUM",
      prompt: "Đoạn code này in ra gì?",
      code: "def add(x, items=[]):\n    items.append(x)\n    return items\n\nadd(1)\nprint(add(2))",
      options: null,
    },
    answer: "[1, 2]",
    explanation: "Giá trị mặc định chỉ được tạo một lần, nên hai lần gọi dùng chung một list.",
  },
];
const NO_REWARD = { gold_earned: 0, gold_lost: 0, knowledge_earned: 0 };

let asked = 0;
let challenge: Challenge | null = null;
/** Lượt hỏi đang mở. Mỗi lượt có mã riêng dù API giả chỉ có hai câu xoay vòng. */
const attempts = new Map<string, { source: MockQuestion; isChallenge: boolean }>();

function ask(isChallenge: boolean): Question {
  const source = questions[asked++ % questions.length] ?? questions[0];
  if (!source) throw new Error("API giả chưa có câu hỏi nào");
  const attemptId = crypto.randomUUID();
  attempts.set(attemptId, { source, isChallenge });
  return { ...source.question, attempt_id: attemptId, context: isChallenge ? "challenge" : "learn" };
}

/** Trả về bản mới thay vì sửa tại chỗ, để kết quả đã gửi cho giao diện không bị đổi theo. */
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
  return { ...NO_REWARD, gold_earned: 10, knowledge_earned: 1 };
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
      challenge = { status: "open", answered: 0, correct: 0, total: 5, pass_mark: 4 };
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
      : refuse(404, "ATTEMPT_NOT_FOUND", "Không tìm thấy câu hỏi.");
  }),
];
