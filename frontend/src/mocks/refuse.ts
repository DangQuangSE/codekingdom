import { HttpResponse } from "msw";
import { REFUSALS } from "./constants";

export function refuse(code: keyof typeof REFUSALS) {
  const { status, message } = REFUSALS[code];
  return HttpResponse.json({ code, message }, { status });
}
