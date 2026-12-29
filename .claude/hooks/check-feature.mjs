/**
 * Chạy mỗi khi AI định dừng. Nếu code đã đổi so với lần đạt gần nhất:
 * 1. chạy công cụ kiểm tra, còn lỗi thì bắt sửa;
 * 2. qua hết thì yêu cầu tự review một lần, vì máy không kiểm được SOLID.
 */
import { runChecks } from "./checks.mjs";
import {
  approvedKey,
  AREAS,
  changedFiles,
  hasReadRules,
  readInput,
  respond,
  sessionState,
  snapshot,
} from "./shared.mjs";

const MAX_FAILED_ROUNDS = 3;
const MAX_LISTED_FILES = 30;
const PROGRESS_KEY = "progress";

const input = readInput();
const state = sessionState(input.session_id);
const subagentsRunning = (input.background_tasks ?? []).some(
  ({ type, status }) => type === "subagent" && status === "running",
);

if (!subagentsRunning) {
  const result = await inspect();
  if (result) respond(result);
}

async function inspect() {
  // Lượt mới của người dùng thì tính lại từ đầu.
  const progress = (input.stop_hook_active && state.get(PROGRESS_KEY)) || {
    failedRounds: 0,
    reviewed: false,
  };
  const changes = findChanges();
  if (changes.length === 0) return null;

  const unread = changes.filter(({ area }) => !hasReadRules(state, area));
  if (unread.length > 0 && progress.failedRounds < MAX_FAILED_ROUNDS) {
    const files = unread.map(({ area }) => AREAS[area]).join(", ");
    return block(
      { ...progress, failedRounds: progress.failedRounds + 1 },
      `Code đã đổi nhưng chưa đọc quy tắc. Đọc toàn bộ ${files}, rồi sửa code cho đúng.`,
    );
  }

  const reports = await Promise.all(changes.map(({ area }) => runChecks(area)));
  const failures = reports.flatMap((report) => report.failures);
  const notes = reports.flatMap((report) => report.notes);

  if (failures.length > 0) {
    if (progress.failedRounds >= MAX_FAILED_ROUNDS) {
      state.remove(PROGRESS_KEY);
      return { systemMessage: "Code CHƯA ĐẠT kiểm tra theo rules/. Xem lại trước khi commit." };
    }
    return block(
      { ...progress, failedRounds: progress.failedRounds + 1 },
      `Kiểm tra chưa đạt. Sửa nguyên nhân, không tắt quy tắc hay bỏ test.\n\n${failures.join("\n\n")}`,
    );
  }
  if (!progress.reviewed) {
    return block({ failedRounds: 0, reviewed: true }, reviewRequest(changes, notes));
  }

  for (const { area, after } of changes) state.set(approvedKey(area), after);
  state.remove(PROGRESS_KEY);
  return { systemMessage: ["Đã đạt kiểm tra theo rules/.", ...notes].join(" ") };
}

function findChanges() {
  return Object.keys(AREAS)
    .map((area) => {
      const after = snapshot(area);
      return { area, after, files: changedFiles(state.get(approvedKey(area)) ?? {}, after) };
    })
    .filter(({ files }) => files.length > 0);
}

function block(progress, reason) {
  state.set(PROGRESS_KEY, progress);
  return { decision: "block", reason };
}

function reviewRequest(changes, notes) {
  const files = changes.flatMap((change) => change.files);
  const listed = files.slice(0, MAX_LISTED_FILES).map((file) => `- ${file}`);
  if (files.length > MAX_LISTED_FILES) listed.push(`- và ${files.length - MAX_LISTED_FILES} file khác`);
  return [
    "Công cụ kiểm tra đã qua. Giờ tự review một lần trước khi kết thúc.",
    `File đã đổi:\n${listed.join("\n")}`,
    `Đối chiếu từng file với ${changes.map(({ area }) => AREAS[area]).join(" và ")}, nhất là:`,
    "- SOLID và phân lớp: file hay hàm nào có hơn một lý do để thay đổi?",
    "- Có dùng đúng mẫu thiết kế trong bảng, và có lớp trừu tượng nào chưa cần không?",
    "- Hành vi mới đã có test chưa?",
    "Có vi phạm thì sửa ngay. Sau đó báo cho người dùng ngắn gọn: đã sửa gì kèm mã quy tắc, hoặc không có vi phạm.",
    ...notes.map((note) => `Phải nói rõ với người dùng: ${note}`),
  ].join("\n");
}
