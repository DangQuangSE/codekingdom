import { http, HttpResponse } from "msw";
import type { Question, Review, ReviewResult } from "../api/client";
import { DAY_MS, REVIEWS_TO_PATCH } from "./constants";

const reviews: Review[] = [];

export function openReview(question: Question): ReviewResult {
  const dueAt = new Date(Date.now() + DAY_MS).toISOString();
  if (!reviews.some(({ code }) => code === question.code)) {
    const { skill, difficulty, prompt, code } = question;
    const id = crypto.randomUUID();
    reviews.push({ id, skill, difficulty, prompt, code, passed: 0, due_at: dueAt, is_due: false });
  }
  return { status: "opened", due_at: dueAt };
}

export const reviewHandlers = [
  http.get("/api/reviews", () =>
    HttpResponse.json({
      due_count: 0,
      open_count: reviews.length,
      reviews_to_patch: REVIEWS_TO_PATCH,
      reviews,
    }),
  ),
];
