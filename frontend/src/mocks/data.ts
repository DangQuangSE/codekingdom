import type { Kingdom, Question, SkillMap } from "../api/client";

export const kingdom: Kingdom = {
  gold: 5000,
  gold_rate_per_hour: 60,
  gold_capacity: 5000,
  knowledge_points: 15,
  combo: 0,
  has_open_challenge: false,
  buildings: [
    { name: "town_hall", level: 1, upgrade_cost: 150, level_capped: false },
    { name: "academy", level: 1, upgrade_cost: 80, level_capped: true },
    { name: "treasury", level: 1, upgrade_cost: 100, level_capped: true },
  ],
};

export type MockQuestion = { question: Question; answer: string; explanation: string };

export const questions: MockQuestion[] = [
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
const UNSEEN = { strength: "unknown", rating: null, answered_count: 0 } as const;

export const skillMap: SkillMap = {
  unlock_cost: 10,
  skills: [
    {
      name: "python_types",
      topic: "python",
      is_unlocked: true,
      strength: "strong",
      rating: 1342,
      answered_count: 18,
    },
    { name: "python_functions", topic: "python", is_unlocked: false, ...UNSEEN },
    { name: "python_classes", topic: "python", is_unlocked: false, ...UNSEEN },
    { name: "python_iterators", topic: "python", is_unlocked: false, ...UNSEEN },
    {
      name: "sql_join",
      topic: "sql",
      is_unlocked: true,
      strength: "weak",
      rating: 1088,
      answered_count: 7,
    },
    { name: "sql_group_by", topic: "sql", is_unlocked: false, ...UNSEEN },
    { name: "sql_null", topic: "sql", is_unlocked: false, ...UNSEEN },
    { name: "sql_window", topic: "sql", is_unlocked: false, ...UNSEEN },
  ],
};
