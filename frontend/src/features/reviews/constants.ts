import type { Review } from "../../api/client";
import type { SpriteName } from "../../components/tiles";

export const BUG_SPRITES: Record<Review["difficulty"], SpriteName> = {
  EASY: "beehive",
  MEDIUM: "bat",
  HARD: "spider",
};

export const TEXT = {
  title: "Sổ Sửa Bug",
  loading: "Đang mở sổ…",
  empty: "Chưa có bug nào. Câu trả lời sai sẽ được ghi vào đây để ôn lại.",
  dueHint: "Câu đến hạn sẽ xuất hiện trước khi bạn học tiếp ở Học Viện.",
  dueNow: "Đến hạn ôn",
  showPrompt: "Xem lại đề",
  study: "Ôn ngay ở Học Viện",
} as const;

export const DATE_FORMAT: Intl.DateTimeFormatOptions = { day: "2-digit", month: "2-digit" };
export const LOCALE = "vi-VN";

export const MESSAGES = {
  passed: (passed: number, total: number) => `Đã ôn đúng ${passed}/${total} lần`,
  dueOn: (date: string) => `Ôn vào ${date}`,
  summary: (openCount: number, dueCount: number) =>
    `${openCount} bug chưa vá, ${dueCount} câu đến hạn.`,
} as const;
