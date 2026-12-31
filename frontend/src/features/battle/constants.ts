import type { Battle } from "../../api/client";

export const POLL_MS = 2000;

/** Thanh máu trước khi vào trận. Số thật do server gửi khi trận bắt đầu. */
const FULL_HEALTH = 100;
export const STANDOFF = {
  status: "waiting",
  boss_health: FULL_HEALTH,
  boss_max_health: FULL_HEALTH,
  castle_health: FULL_HEALTH,
  castle_max_health: FULL_HEALTH,
} as const;

export const VERDICTS: Record<Battle["status"], string | null> = {
  open: null,
  won: "Chiến thắng! Boss đã bị tiêu diệt.",
  lost: "Thành trì đã sập. Bạn không mất gì và có thể đánh lại ngay.",
};

export const TEXT = {
  title: "Săn Boss",
  rules:
    "NoneType Phantom luôn đánh vào kỹ năng yếu nhất của bạn. Trả lời đúng để trừ máu Boss, câu càng khó trừ càng nhiều. Boss ra đòn đều đặn cả khi bạn đang đọc câu hỏi, nên hãy hạ nó trước khi thành trì sập. Kết quả trận không đổi điểm kỹ năng hay combo.",
  start: "Vào trận",
  next: "Câu tiếp theo",
  retry: "Đánh trận mới",
  leave: "Rời trận",
  leaveHint: "Rời đi thì Boss vẫn tiếp tục ra đòn.",
  boss: "NoneType Phantom",
  castle: "Thành trì",
  scores: "Kết quả theo kỹ năng",
} as const;

export const MESSAGES = {
  health: (health: number, max: number) => `${health}/${max} máu`,
  nextHit: (seconds: number) => `Boss ra đòn sau ${seconds} giây.`,
  score: (correct: number, total: number) => `đúng ${correct}/${total}`,
  review: (skill: string) => `Nên ôn thêm: ${skill}.`,
  reward: (gold: number, knowledge: number) => `+${gold} vàng, +${knowledge} Điểm Tri Thức.`,
  goldLost: (amount: number) => `Kho Báu đầy nên mất ${amount} vàng.`,
} as const;
