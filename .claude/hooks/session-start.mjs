/** Ghi mốc để biết AI đã sửa gì trong phiên. Quên việc đã đọc quy tắc nếu ngữ cảnh bị xóa. */
import { approvedKey, AREAS, readInput, readKey, sessionState, snapshot } from "./shared.mjs";

const input = readInput();
const state = sessionState(input.session_id);

for (const area of Object.keys(AREAS)) {
  if (!state.get(approvedKey(area))) state.set(approvedKey(area), snapshot(area));
  if (["clear", "compact"].includes(input.source)) state.remove(readKey(area));
}
