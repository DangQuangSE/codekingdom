/** API giả cho `pnpm dev:mock`, để làm giao diện mà không cần chạy backend. */
import { setupWorker } from "msw/browser";
import { battleHandlers } from "./battle";
import { kingdomHandlers } from "./kingdom";
import { quizHandlers } from "./quiz";
import { reviewHandlers } from "./reviews";
import { sessionHandlers } from "./session";
import { skillHandlers } from "./skills";

const worker = setupWorker(
  ...sessionHandlers,
  ...kingdomHandlers,
  ...quizHandlers,
  ...battleHandlers,
  ...reviewHandlers,
  ...skillHandlers,
);

let starting: ReturnType<typeof worker.start> | undefined;

/** Ở chế độ dev, React chạy effect hai lần, còn MSW báo lỗi nếu bị bật lần thứ hai. */
export function startWorker() {
  starting ??= worker.start({ onUnhandledFrame: "bypass" });
  return starting;
}
