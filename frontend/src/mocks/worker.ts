/** API giả cho `pnpm dev:mock`, để làm giao diện mà không cần chạy backend. */
import { http, HttpResponse } from "msw";
import { setupWorker } from "msw/browser";
import type { AnswerResult, Kingdom, Question } from "../api/client";

const kingdom: Kingdom = {
  gold: 120,
  gold_rate_per_hour: 60,
  gold_capacity: 200,
  knowledge_points: 0,
  combo: 0,
  buildings: [
    { name: "town_hall", level: 2, upgrade_cost: 300, level_capped: false },
    { name: "academy", level: 1, upgrade_cost: 80, level_capped: false },
    { name: "treasury", level: 2, upgrade_cost: 200, level_capped: true },
  ],
};

const questions: (Question & { answer: string; explanation: string })[] = [
  {
    attempt_id: "00000000-0000-4000-8000-000000000001",
    skill: "Kiểu dữ liệu",
    kind: "output",
    difficulty: "EASY",
    prompt: "Đoạn code này in ra gì?",
    code: "a = [1, 2]\nb = a\nb.append(3)\nprint(a)",
    options: ["[1, 2]", "[1, 2, 3]", "[3]", "Báo lỗi"],
    answer: "[1, 2, 3]",
    explanation: "a và b cùng trỏ tới một list, nên thêm vào b cũng là thêm vào a.",
  },
  {
    attempt_id: "00000000-0000-4000-8000-000000000002",
    skill: "Hàm và phạm vi biến",
    kind: "output",
    difficulty: "MEDIUM",
    prompt: "Đoạn code này in ra gì?",
    code: "def add(x, items=[]):\n    items.append(x)\n    return items\n\nadd(1)\nprint(add(2))",
    options: null,
    answer: "[1, 2]",
    explanation: "Giá trị mặc định chỉ được tạo một lần, nên hai lần gọi dùng chung một list.",
  },
];
let asked = 0;

export const worker = setupWorker(
  http.post("/api/session/guest", () => new HttpResponse(null, { status: 204 })),
  http.get("/api/kingdom", () => HttpResponse.json(kingdom)),
  http.post("/api/buildings/:name/upgrade", () =>
    HttpResponse.json(
      { code: "LEVEL_CHANGED", message: "Bản giả lập chưa hỗ trợ nâng cấp." },
      { status: 409 },
    ),
  ),
  http.post("/api/questions/next", () => {
    const { answer: _, explanation: __, ...question } = questions[asked++ % questions.length]!;
    return HttpResponse.json<Question>(question);
  }),
  http.post("/api/attempts/:id/answer", async ({ params, request }) => {
    const question = questions.find((item) => item.attempt_id === params.id)!;
    const { answer } = (await request.json()) as { answer: string };
    const isCorrect = answer.trim() === question.answer;
    kingdom.combo = isCorrect ? kingdom.combo + 1 : 0;
    return HttpResponse.json<AnswerResult>({
      is_correct: isCorrect,
      correct_answer: question.answer,
      explanation: question.explanation,
      gold_earned: isCorrect ? 10 : 0,
      knowledge_earned: isCorrect ? 1 : 0,
      combo: kingdom.combo,
    });
  }),
);
