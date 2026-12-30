import type { Notebook, Review } from "../../api/client";
import { DATE_FORMAT, LOCALE, MESSAGES, TEXT } from "./constants";

export function describeDue({ is_due, due_at }: Pick<Review, "is_due" | "due_at">): string {
  if (is_due) return TEXT.dueNow;
  return MESSAGES.dueOn(new Intl.DateTimeFormat(LOCALE, DATE_FORMAT).format(new Date(due_at)));
}

export function describeNotebook({
  due_count,
  open_count,
}: Pick<Notebook, "due_count" | "open_count">): string {
  return MESSAGES.summary(open_count, due_count);
}
