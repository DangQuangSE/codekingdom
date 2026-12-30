import { http, HttpResponse } from "msw";
import type { Battle, Question } from "../api/client";
import { BATTLE } from "./constants";
import { refuse } from "./refuse";

type MockBattle = Pick<Battle, "id" | "boss_health" | "scores"> & {
  startedAt: number;
  finishedAt: number | null;
};

let current: MockBattle | null = null;

function newBattle(): MockBattle {
  return {
    id: crypto.randomUUID(),
    boss_health: BATTLE.health,
    scores: [],
    startedAt: Date.now(),
    finishedAt: null,
  };
}

function toView(battle: MockBattle): Battle {
  const elapsed = (battle.finishedAt ?? Date.now()) - battle.startedAt;
  const hits = Math.floor(elapsed / BATTLE.hitMs);
  const castleHealth = Math.max(0, BATTLE.health - hits * BATTLE.hitDamage);
  const mistaken = battle.scores.find(({ correct, total }) => correct < total);
  return {
    id: battle.id,
    status: battle.finishedAt ? "won" : castleHealth > 0 ? "open" : "lost",
    boss_health: battle.boss_health,
    boss_max_health: BATTLE.health,
    castle_health: castleHealth,
    castle_max_health: BATTLE.health,
    seconds_to_next_hit: Math.ceil((BATTLE.hitMs - (elapsed % BATTLE.hitMs)) / 1000),
    scores: battle.scores,
    skill_to_review: mistaken?.skill ?? null,
  };
}

export function isBattleOpen(): boolean {
  return current !== null && toView(current).status === "open";
}

export function recordBattleAnswer(question: Question, isCorrect: boolean): Battle | null {
  if (!current) return null;
  const { skill, difficulty } = question;
  const others = current.scores.filter((score) => score.skill !== skill);
  const score = current.scores.find((item) => item.skill === skill) ?? { correct: 0, total: 0 };
  const correct = score.correct + (isCorrect ? 1 : 0);
  current.scores = [...others, { skill, correct, total: score.total + 1 }];
  if (isCorrect && isBattleOpen()) {
    current.boss_health = Math.max(0, current.boss_health - BATTLE.damage[difficulty]);
    if (current.boss_health === 0) current.finishedAt = Date.now();
  }
  return toView(current);
}

export const battleHandlers = [
  http.post("/api/battles", () => {
    const battle = current && isBattleOpen() ? current : newBattle();
    current = battle;
    return HttpResponse.json(toView(battle));
  }),
  http.get("/api/battles/:id", ({ params }) =>
    current && current.id === params.id ? HttpResponse.json(toView(current)) : refuse("BATTLE_NOT_FOUND"),
  ),
];
