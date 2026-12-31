import { http, HttpResponse } from "msw";
import { kingdom, skillMap } from "./data";
import { refuse } from "./refuse";

export const skillHandlers = [
  http.get("/api/skills", () => HttpResponse.json(skillMap)),
  http.post("/api/skills/:name/unlock", ({ params }) => {
    const skill = skillMap.skills.find(({ name }) => name === params.name);
    if (!skill || skill.is_unlocked) {
      return refuse("SKILL_ALREADY_UNLOCKED");
    }
    if (kingdom.knowledge_points < skillMap.unlock_cost) {
      return refuse("NOT_ENOUGH_KNOWLEDGE");
    }
    kingdom.knowledge_points -= skillMap.unlock_cost;
    skill.is_unlocked = true;
    return HttpResponse.json(skillMap);
  }),
];
