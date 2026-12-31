import type { Skill } from "../../api/client";

export const TOPICS = ["python", "sql"] as const;

export const TOPIC_NAMES: Record<Skill["topic"], string> = { python: "Python", sql: "SQL" };

export const STRENGTH_NAMES: Record<Skill["strength"], string> = {
  unknown: "Chưa đủ dữ liệu",
  weak: "Còn yếu",
  average: "Khá",
  strong: "Vững",
};

export const METER_MIN = 800;
export const METER_MAX = 1600;

export const TEXT = {
  title: "Kỹ năng",
  loading: "Đang tải kỹ năng…",
  unlock: "Mở kỹ năng",
  points: "điểm",
  questions: "câu",
} as const;

export const unlockHint = (cost: number, owned: number) =>
  `Câu hỏi chỉ lấy từ kỹ năng đã mở. Mở thêm một kỹ năng tốn ${cost} Điểm Tri Thức, bạn đang có ${owned}.`;

export const meterLabel = (rating: number) => `Trình độ ${rating} điểm`;
