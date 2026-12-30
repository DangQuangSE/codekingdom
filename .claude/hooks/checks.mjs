/** Các lệnh kiểm tra của từng vùng code. */
import { spawn } from "node:child_process";
import { existsSync, realpathSync } from "node:fs";
import { connect } from "node:net";
import path from "node:path";
import { ROOT } from "./shared.mjs";

// VS Code có thể mở repo bằng `d:\` thay vì `D:\`. Vitest coi đó là hai nơi khác nhau và không tìm thấy test.
const REAL_ROOT = realpathSync.native(ROOT);
const COMMAND_TIMEOUT_MS = 120_000;
const MAX_OUTPUT = 2_500;
const LOCAL_TEST_DATABASE = {
  port: 5434, // khớp với compose.yml
  url: "postgresql+psycopg://codekingdom:codekingdom@localhost:5434/codekingdom_test",
};

/** Trả về danh sách lỗi và ghi chú. Danh sách lỗi rỗng nghĩa là đạt. */
export async function runChecks(area) {
  return area === "backend" ? checkBackend() : checkFrontend();
}

async function checkBackend() {
  const cwd = path.join(REAL_ROOT, "backend");
  const bin = path.join(cwd, ".venv", process.platform === "win32" ? "Scripts" : "bin");
  if (!existsSync(bin)) return missing("backend", "uv sync");

  const env = { PYTHONUTF8: "1" };
  const notes = [];
  if (!process.env.TEST_DATABASE_URL) {
    if (await isListening(LOCAL_TEST_DATABASE.port)) env.TEST_DATABASE_URL = LOCAL_TEST_DATABASE.url;
    else notes.push("PostgreSQL chưa bật nên các test cần database đã bị bỏ qua.");
  }
  const tool = (name, ...args) => run(name, path.join(bin, name), args, cwd, env);
  return {
    failures: await failuresOf([
      tool("ruff", "check", "."),
      tool("ruff", "format", "--check", "."),
      tool("mypy"),
      tool("lint-imports"),
      tool("pytest", "-q"),
    ]),
    notes,
  };
}

async function checkFrontend() {
  const cwd = path.join(REAL_ROOT, "frontend");
  const modules = path.join(cwd, "node_modules");
  if (!existsSync(modules)) return missing("frontend", "pnpm install");

  const tool = (name, script, ...args) =>
    run(name, process.execPath, [path.join(modules, script), ...args], cwd, {
      NEXT_TELEMETRY_DISABLED: "1",
    });
  const typecheck = async () => {
    const generated = await tool("next typegen", "next/dist/bin/next", "typegen");
    return generated.ok ? tool("tsc", "typescript/bin/tsc", "--noEmit") : generated;
  };
  return {
    failures: await failuresOf([
      typecheck(),
      tool("eslint", "eslint/bin/eslint.js", ".", "--max-warnings=0"),
      tool("vitest", "vitest/vitest.mjs", "run"),
    ]),
    notes: [],
  };
}

function missing(area, command) {
  return { failures: [`Chưa cài thư viện: chạy \`${command}\` trong ${area}/.`], notes: [] };
}

async function failuresOf(runs) {
  const results = await Promise.all(runs);
  return results.filter(({ ok }) => !ok).map(({ name, output }) => `### ${name}\n${output}`);
}

function run(name, command, args, cwd, env) {
  return new Promise((resolve) => {
    let output = "";
    const child = spawn(command, args, {
      cwd,
      env: { ...process.env, ...env, NO_COLOR: "1" },
      timeout: COMMAND_TIMEOUT_MS,
      windowsHide: true,
    });
    const collect = (chunk) => (output += chunk);
    child.stdout.setEncoding("utf8").on("data", collect);
    child.stderr.setEncoding("utf8").on("data", collect);
    child.on("error", (error) => resolve({ name, ok: false, output: error.message }));
    child.on("close", (code, signal) => {
      const reason = signal ? `Bị dừng (${signal}), có thể do quá thời gian.\n` : "";
      resolve({ name, ok: code === 0, output: reason + output.trim().slice(-MAX_OUTPUT) });
    });
  });
}

function isListening(port) {
  return new Promise((resolve) => {
    const socket = connect({ host: "127.0.0.1", port, timeout: 1000 });
    const finish = (listening) => {
      socket.destroy();
      resolve(listening);
    };
    socket.on("connect", () => finish(true));
    socket.on("timeout", () => finish(false));
    socket.on("error", () => finish(false));
  });
}
