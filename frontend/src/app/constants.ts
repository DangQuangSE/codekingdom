import type { SpriteName } from "../components/tiles";

export const TEXT = {
  title: "CodeKingdom",
  description: "Web game ôn Python và SQL: trả lời câu hỏi để dựng lại vương quốc.",
  loading: "Đang tải thành trì…",
  dock: "Các nơi trong vương quốc",
} as const;

export const ROUTES = {
  kingdom: "/",
  academy: "/academy",
  trial: "/trial",
  battle: "/battle",
  notebook: "/notebook",
  skills: "/skills",
} as const;

export type Route = (typeof ROUTES)[keyof typeof ROUTES];

type DockItem = { route: Route; label: string; sprite: SpriteName };

export const DOCK: readonly DockItem[] = [
  { route: ROUTES.kingdom, label: "Vương quốc", sprite: "sign" },
  { route: ROUTES.academy, label: "Học Viện", sprite: "wizard" },
  { route: ROUTES.battle, label: "Săn Boss", sprite: "ghost" },
  { route: ROUTES.notebook, label: "Sổ Bug", sprite: "spider" },
  { route: ROUTES.skills, label: "Kỹ năng", sprite: "staff" },
];

export const MESSAGES = {
  due: (count: number) => `${count} câu đến hạn ôn`,
} as const;
