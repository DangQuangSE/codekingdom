import type { Skill } from "../../api/client";
import type { SpriteName } from "../../components/tiles";

export const TOPICS = ["python", "sql"] as const;

export const TOPIC_NAMES: Record<Skill["topic"], string> = { python: "Python", sql: "SQL" };

export const STRENGTH_NAMES: Record<Skill["strength"], string> = {
  unknown: "Chưa đủ dữ liệu",
  weak: "Còn yếu",
  average: "Khá",
  strong: "Vững",
};

export const LOCKED_SPRITE: SpriteName = "emptyPotion";
export const STRENGTH_SPRITES: Record<Skill["strength"], SpriteName> = {
  unknown: "potion",
  weak: "redPotion",
  average: "potion",
  strong: "greenPotion",
};

export const METER_MIN = 800;
export const METER_MAX = 1600;

export const TEXT = {
  title: "Tháp Oracle: cây kỹ năng",
  loading: "Đang tải kỹ năng…",
  unlock: "Mở kỹ năng",
  points: "điểm",
  questions: "câu",
} as const;

export const unlockHint = (cost: number, owned: number) =>
  `Câu hỏi chỉ lấy từ kỹ năng đã mở. Mở thêm một kỹ năng tốn ${cost} Điểm Tri Thức, bạn đang có ${owned}.`;

export const meterLabel = (rating: number) => `Trình độ ${rating} điểm`;
