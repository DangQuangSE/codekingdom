import { HttpResponse } from "msw";

export function refuse(status: number, code: string, message: string) {
  return HttpResponse.json({ code, message }, { status });
}
