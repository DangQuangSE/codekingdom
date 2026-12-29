/** Chặn sửa code khi chưa đọc quy tắc. Hỏi người dùng khi AI định sửa chính các quy tắc. */
import { areaOf, AREAS, hasReadRules, readInput, repoPath, respond, sessionState } from "./shared.mjs";

const PROTECTED = [
  "rules/",
  ".claude/",
  "backend/ruff.toml",
  "backend/.importlinter",
  "frontend/eslint.config.mjs",
  "frontend/tsconfig.json",
];

const input = readInput();
const { file_path: file, notebook_path: notebook } = input.tool_input ?? {};
const relative = repoPath(file ?? notebook, input.cwd);
const area = areaOf(relative);

function decide(permissionDecision, permissionDecisionReason) {
  respond({
    hookSpecificOutput: {
      hookEventName: "PreToolUse",
      permissionDecision,
      permissionDecisionReason,
    },
  });
}

if (area && !hasReadRules(sessionState(input.session_id), area, input.agent_id)) {
  decide(
    "deny",
    `Chưa đọc quy tắc. Dùng công cụ Read đọc toàn bộ ${AREAS[area]} (không dùng offset hay limit), ` +
      "rồi sửa lại theo đúng quy tắc.",
  );
} else if (PROTECTED.some((prefix) => relative?.startsWith(prefix))) {
  decide("ask", `${relative} là quy tắc hoặc cấu hình kiểm tra. Chỉ sửa khi người dùng đồng ý.`);
}
