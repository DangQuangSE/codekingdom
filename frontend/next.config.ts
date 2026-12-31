import type { NextConfig } from "next";
import { PHASE_DEVELOPMENT_SERVER } from "next/constants";

const shared: NextConfig = {
  // Quy tắc cho AI do dự án tự quản lý, không để Next.js tự sinh AGENTS.md.
  agentRules: false,
  // Huy hiệu của Next.js che mất nút trên thanh chuyển màn khi thử ở màn hình điện thoại.
  devIndicators: false,
  experimental: { agentUpgrade: false },
};

export default function config(phase: string): NextConfig {
  if (phase !== PHASE_DEVELOPMENT_SERVER) {
    // Xuất file tĩnh, không cần server Node khi deploy.
    return { ...shared, output: "export" };
  }
  // `rewrites` không dùng được cùng `output: "export"`, nên chỉ bật lúc dev. Nhờ đó frontend và
  // /api chung một domain như lúc deploy, không cần CORS và cookie hoạt động bình thường.
  const backend = process.env.BACKEND_URL ?? "http://127.0.0.1:8000";
  return {
    ...shared,
    rewrites: async () => [{ source: "/api/:path*", destination: `${backend}/api/:path*` }],
  };
}
