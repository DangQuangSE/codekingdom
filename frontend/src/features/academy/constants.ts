import type { Question, ReviewResult } from "../../api/client";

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
