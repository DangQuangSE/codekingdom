/** Phần dùng chung của các hook: vùng code, trạng thái phiên, dấu vết file. */
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");

/** Mỗi vùng code có đúng một file quy tắc. */
export const AREAS = {
  backend: "rules/backend.md",
  frontend: "rules/frontend.md",
};

export function readInput() {
  return JSON.parse(readFileSync(0, "utf8"));
}

export function respond(output) {
  process.stdout.write(JSON.stringify(output));
}

/** Đường dẫn tính từ gốc repo, dùng dấu `/`. Trả về null nếu file nằm ngoài repo. */
export function repoPath(file, cwd) {
  if (!file) return null;
  const relative = path.relative(ROOT, path.resolve(cwd ?? ROOT, file)).replaceAll("\\", "/");
  return relative.startsWith("../") || path.isAbsolute(relative) ? null : relative;
}

export function areaOf(relative) {
  return Object.keys(AREAS).find((area) => relative?.startsWith(`${area}/`));
}

/** Trạng thái theo phiên, để ngoài repo. Mỗi mục một file để các hook chạy song song không ghi đè. */
export function sessionState(sessionId) {
  const project = hash(ROOT).slice(0, 12);
  const folder = path.join(tmpdir(), "codekingdom-hooks", project, hash(String(sessionId)));
  const fileOf = (key) => path.join(folder, `${hash(key)}.json`);
  return {
    get: (key) => (existsSync(fileOf(key)) ? JSON.parse(readFileSync(fileOf(key), "utf8")) : null),
    set: (key, value) => {
      mkdirSync(folder, { recursive: true });
      writeFileSync(fileOf(key), JSON.stringify(value));
    },
    remove: (key) => rmSync(fileOf(key), { force: true }),
  };
}

export const readKey = (area, agentId) => `read:${area}:${agentId ?? "main"}`;
export const approvedKey = (area) => `approved:${area}`;

/** Dấu vết của file quy tắc. Quy tắc đổi thì phải đọc lại. */
export function rulesHash(area) {
  return hash(readFileSync(path.join(ROOT, AREAS[area])));
}

export function hasReadRules(state, area, agentId) {
  return state.get(readKey(area, agentId)) === rulesHash(area);
}

/** Bản đồ file -> dấu vết nội dung. Không đổi khi commit, nên commit trước khi dừng vẫn bị kiểm tra. */
export function snapshot(area) {
  const listed = execFileSync(
    "git",
    ["ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", area],
    { cwd: ROOT, encoding: "utf8" },
  );
  const files = [...new Set(listed.split("\0"))].filter(
    (file) => file && existsSync(path.join(ROOT, file)),
  );
  return Object.fromEntries(
    files.sort().map((file) => [file, hash(readFileSync(path.join(ROOT, file)))]),
  );
}

export function changedFiles(before, after) {
  const names = new Set([...Object.keys(before), ...Object.keys(after)]);
  return [...names].filter((name) => before[name] !== after[name]).sort();
}

function hash(content) {
  return createHash("sha256").update(content).digest("hex");
}
