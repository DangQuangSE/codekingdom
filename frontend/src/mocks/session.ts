import { http, HttpResponse } from "msw";
import type { Credentials, SessionInfo } from "../api/client";
import { refuse } from "./refuse";

const passwords = new Map<string, string>();
let session: SessionInfo | null = { username: null };

export function isSignedIn() {
  return session !== null;
}

function signIn(username: string | null) {
  session = { username };
  return new HttpResponse(null, { status: 204 });
}

async function readCredentials(request: Request) {
  const { username, password } = (await request.json()) as Credentials;
  return { username: username.trim().toLowerCase(), password };
}

export const sessionHandlers = [
  http.get("/api/session", () =>
    session ? HttpResponse.json(session) : refuse("NOT_SIGNED_IN"),
  ),
  http.post("/api/session/guest", () => signIn(null)),
  http.post("/api/session/register", async ({ request }) => {
    const { username, password } = await readCredentials(request);
    if (passwords.has(username)) {
      return refuse("USERNAME_TAKEN");
    }
    passwords.set(username, password);
    return signIn(username);
  }),
  http.post("/api/session/login", async ({ request }) => {
    const { username, password } = await readCredentials(request);
    if (passwords.get(username) !== password) {
      return refuse("WRONG_CREDENTIALS");
    }
    return signIn(username);
  }),
  http.post("/api/session/logout", () => {
    session = null;
    return new HttpResponse(null, { status: 204 });
  }),
];
