import type { Notebook, Review } from "../../api/client";
import { DATE_FORMAT, LOCALE, TEXT } from "./constants";

export function describeDue({ is_due, due_at }: Pick<Review, "is_due" | "due_at">): string {
  if (is_due) return TEXT.dueNow;
  return `Ôn vào ${new Intl.DateTimeFormat(LOCALE, DATE_FORMAT).format(new Date(due_at))}`;
}

export function describeNotebook({
  due_count,
  open_count,
}: Pick<Notebook, "due_count" | "open_count">): string {
  return `${open_count} bug chưa vá, ${due_count} câu đến hạn.`;
}
