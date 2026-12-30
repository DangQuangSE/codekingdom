import createClient from "openapi-fetch";
import { CONNECTION_ERROR, MAX_RETRIES } from "./constants";
import type { components, paths } from "./schema";

type Schemas = components["schemas"];
export type SessionInfo = Schemas["SessionOut"];
export type Credentials = Schemas["CredentialsIn"];
export type Kingdom = Schemas["KingdomOut"];
export type Building = Schemas["BuildingOut"];
export type SkillMap = Schemas["SkillMapOut"];
export type Skill = Schemas["SkillOut"];
export type Question = Schemas["QuestionOut"];
export type Challenge = Schemas["ChallengeOut"];
export type ChallengeTurn = Schemas["ChallengeTurnOut"];
export type Battle = Schemas["BattleOut"];
export type Notebook = Schemas["NotebookOut"];
export type Review = Schemas["ReviewOut"];
export type ReviewResult = Schemas["ReviewResultOut"];
export type AnswerResult = Schemas["AnswerOut"];

export const api = createClient<paths>();

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

/** Trả về dữ liệu, hoặc ném ApiError để TanStack Query xử lý. */
export async function unwrap<T>(
  request: Promise<{ data?: T; error?: unknown; response: Response }>,
): Promise<T> {
  const { data, error, response } = await request;
  if (response.ok) return data as T;
  const { code, message } = (error ?? {}) as { code?: string; message?: string };
  throw new ApiError(
    response.status,
    code ?? "UNKNOWN",
    message ?? CONNECTION_ERROR,
  );
}

export function isSignedOut(error: unknown): boolean {
  return error instanceof ApiError && error.status === 401;
}

/** Lỗi có chủ đích từ server (401, 409...) thì thử lại cũng vô ích. */
export function shouldRetry(failureCount: number, error: unknown): boolean {
  return !(error instanceof ApiError && error.status < 500) && failureCount < MAX_RETRIES;
}
