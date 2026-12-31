import type { Challenge, Question, ReviewResult } from "../../api/client";

export const QUESTION_LABELS: Record<Question["context"], string> = {
  learn: "",
  review: "Ôn lại bug · ",
  challenge: "Thử thách · ",
  boss: "Trận Boss · ",
};

export const REVIEW_MESSAGES: Record<ReviewResult["status"], string> = {
  opened: "Câu này đã vào Sổ Sửa Bug. Ngày mai bạn sẽ gặp một câu tương tự.",
  advanced: "Ôn đúng! Bug này gần được vá hơn.",
  restarted: "Bug này được hẹn ôn lại từ đầu, bắt đầu từ ngày mai.",
  patched: "Đã vá xong bug! Phần thưởng thêm nằm trong số vàng ở trên.",
};

export const NEXT_LABELS: Record<Challenge["status"], string | null> = {
  open: "Câu tiếp theo",
  failed: "Thử lại",
  passed: null,
};

export const VERDICTS: Record<Challenge["status"], string | null> = {
  open: null,
  passed: "Vượt qua thử thách! Tòa Thị Chính đã lên cấp.",
  failed: "Chưa đủ câu đúng. Bạn không mất vàng và có thể thử lại ngay.",
};

export const TEXT = {
  title: "Học Viện",
  start: "Bắt đầu học",
  next: "Câu tiếp theo",
  challengeTitle: "Thử thách Tòa Thị Chính",
  startChallenge: "Vào thử thách",
  leaveChallenge: "Về Học Viện",
  challengeIntro: "Trả lời đúng ít nhất 4 trong 5 câu để nâng cấp. Chỉ trừ vàng khi vượt qua. Trong lúc thử thách còn dở, bạn chưa nâng được công trình khác.",
  right: "Đúng!",
  wrong: "Chưa đúng. Đáp án là:",
  typedAnswer: "Kết quả in ra",
  submit: "Trả lời",
  report: "Báo lỗi câu hỏi",
  reportReason: "Câu này sai ở đâu?",
  sendReport: "Gửi",
  reportSent: "Đã gửi báo lỗi. Cảm ơn bạn!",
} as const;

export const REPORT_LENGTH = { min: 5, max: 1000 } as const;

export const MESSAGES = {
  progress: (answered: number, total: number, correct: number) =>
    `Đã trả lời ${answered}/${total} câu, đúng ${correct}.`,
  passMark: (passMark: number) => `Cần đúng ${passMark}.`,
  gold: (amount: number) => `+${amount} vàng`,
  knowledge: (amount: number) => `+${amount} Điểm Tri Thức`,
  combo: (streak: number) => `combo ${streak}`,
  goldLost: (amount: number) => `Kho Báu đầy nên mất ${amount} vàng.`,
} as const;
