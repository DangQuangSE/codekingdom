/** Ghi nhận AI đã đọc trọn một file quy tắc. Chỉ đọc một đoạn thì không tính. */
import {
  AREAS,
  readInput,
  readKey,
  repoPath,
  rulesHash,
  sessionState,
} from "./shared.mjs";

const input = readInput();
const { file_path: file, offset, limit } = input.tool_input ?? {};
const relative = repoPath(file, input.cwd)?.toLowerCase();
const area = Object.keys(AREAS).find((name) => AREAS[name] === relative);

if (area && offset == null && limit == null) {
  sessionState(input.session_id).set(readKey(area, input.agent_id), rulesHash(area));
}
