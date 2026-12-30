/** API giả cho `pnpm dev:mock`, để làm giao diện mà không cần chạy backend. */
import { http, HttpResponse } from "msw";
import { setupWorker } from "msw/browser";
import type { AnswerResult, Kingdom, Question } from "../api/client";
import { skillHandlers } from "./skills";
import { isSignedIn, sessionHandlers } from "./session";
import { refuse } from "./refuse";

const kingdom: Kingdom = {
  gold: 5000,
  gold_rate_per_hour: 60,
  gold_capacity: 5000,
  knowledge_points: 15,
  combo: 0,
  buildings: [
    { name: "town_hall", level: 1, upgrade_cost: 150, level_capped: false },
    { name: "academy", level: 1, upgrade_cost: 80, level_capped: true },
    { name: "treasury", level: 1, upgrade_cost: 100, level_capped: true },
  ],
};

type MockQuestion = { question: Question; answer: string; explanation: string };

const questions: MockQuestion[] = [
  {
    question: {
      attempt_id: "00000000-0000-4000-8000-000000000001",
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
let asked = 0;

/** Khác backend thật: nâng Tòa Thị Chính không cần chuỗi câu hỏi, để xem được hiệu ứng nâng cấp. */
function upgrade(name: unknown) {
  const building = kingdom.buildings.find((candidate) => candidate.name === name);
  if (!building) return refuse(404, "BUILDING_NOT_FOUND", "Không tìm thấy công trình.");
  if (building.level_capped) return refuse(409, "LEVEL_CAPPED", "Hãy nâng cấp Tòa Thị Chính trước.");
  if (kingdom.gold < building.upgrade_cost) {
    return refuse(409, "NOT_ENOUGH_GOLD", "Không đủ vàng để nâng cấp.");
  }
  kingdom.gold -= building.upgrade_cost;
  building.level += 1;
  building.upgrade_cost *= 2;
  const townHallLevel = kingdom.buildings.find((other) => other.name === "town_hall")?.level ?? 1;
  for (const other of kingdom.buildings) {
    other.level_capped = other.name !== "town_hall" && other.level >= townHallLevel;
  }
  return HttpResponse.json(kingdom);
}

const worker = setupWorker(
  ...sessionHandlers,
  ...skillHandlers(kingdom),
  http.get("/api/kingdom", () =>
    isSignedIn() ? HttpResponse.json(kingdom) : refuse(401, "NOT_SIGNED_IN", "Hãy bắt đầu chơi."),
  ),
  http.post("/api/buildings/:name/upgrade", ({ params }) => upgrade(params.name)),
  http.post("/api/questions/next", () =>
    HttpResponse.json(questions[asked++ % questions.length]?.question),
  ),
  http.post("/api/attempts/:id/answer", async ({ params, request }) => {
    const asking = questions.find(({ question }) => question.attempt_id === params.id);
    if (!asking) return refuse(404, "ATTEMPT_NOT_FOUND", "Không tìm thấy câu hỏi.");
    const { answer } = (await request.json()) as { answer: string };
    const isCorrect = answer.trim() === asking.answer;
    kingdom.combo = isCorrect ? kingdom.combo + 1 : 0;
    kingdom.knowledge_points += isCorrect ? 1 : 0;
    return HttpResponse.json<AnswerResult>({
      is_correct: isCorrect,
      correct_answer: asking.answer,
      explanation: asking.explanation,
      gold_earned: isCorrect ? 10 : 0,
      gold_lost: 0,
      knowledge_earned: isCorrect ? 1 : 0,
      combo: kingdom.combo,
    });
  }),
);

let starting: ReturnType<typeof worker.start> | undefined;

/** Ở chế độ dev, React chạy effect hai lần, còn MSW báo lỗi nếu bị bật lần thứ hai. */
export function startWorker() {
  starting ??= worker.start({ onUnhandledFrame: "bypass" });
  return starting;
}
