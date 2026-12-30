import { http, HttpResponse } from "msw";
import type { Kingdom, SkillMap } from "../api/client";
import { refuse } from "./refuse";

const UNSEEN = { strength: "unknown", rating: null, answered_count: 0 } as const;

const skillMap: SkillMap = {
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

export const skillHandlers = (kingdom: Kingdom) => [
  http.get("/api/skills", () => HttpResponse.json(skillMap)),
  http.post("/api/skills/:name/unlock", ({ params }) => {
    const skill = skillMap.skills.find(({ name }) => name === params.name);
    if (!skill || skill.is_unlocked) {
      return refuse(409, "SKILL_ALREADY_UNLOCKED", "Bạn đã mở kỹ năng này rồi.");
    }
    if (kingdom.knowledge_points < skillMap.unlock_cost) {
      return refuse(409, "NOT_ENOUGH_KNOWLEDGE", "Không đủ Điểm Tri Thức để mở kỹ năng.");
    }
    kingdom.knowledge_points -= skillMap.unlock_cost;
    skill.is_unlocked = true;
    return HttpResponse.json(skillMap);
  }),
];
