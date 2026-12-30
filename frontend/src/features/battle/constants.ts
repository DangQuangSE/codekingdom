import type { Battle } from "../../api/client";

export const POLL_MS = 2000;

export const VERDICTS: Record<Battle["status"], string | null> = {
  open: null,
  won: "Chiến thắng! Boss đã bị tiêu diệt.",
  lost: "Thành trì đã sập. Bạn không mất gì và có thể đánh lại ngay.",
};

export const TEXT = {
  title: "Săn Boss",
  invite: "NoneType Phantom đang rình rập và luôn đánh vào kỹ năng yếu nhất của bạn.",
  enter: "Đến chỗ Boss",
  rules:
    "Trả lời đúng để trừ máu Boss, câu càng khó trừ càng nhiều. Boss ra đòn đều đặn cả khi bạn đang đọc câu hỏi, nên hãy hạ nó trước khi thành trì sập. Kết quả trận không đổi điểm kỹ năng hay combo.",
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
  health: (name: string, health: number, max: number) => `${name}: ${health}/${max} máu`,
  nextHit: (seconds: number) => `Boss ra đòn sau ${seconds} giây.`,
  score: (correct: number, total: number) => `đúng ${correct}/${total}`,
  review: (skill: string) => `Nên ôn thêm: ${skill}.`,
  reward: (gold: number, knowledge: number) => `+${gold} vàng, +${knowledge} Điểm Tri Thức.`,
  goldLost: (amount: number) => `Kho Báu đầy nên mất ${amount} vàng.`,
} as const;
