import type { Building } from "../../api/client";

export const BUILDING_EFFECTS: Record<Building["name"], string> = {
  town_hall: "Trung tâm của vương quốc. Công trình khác không thể vượt cấp Tòa Thị Chính. Muốn nâng cấp phải vượt qua một bài thử thách.",
  academy: "Nơi The Oracle ra câu hỏi Python và SQL. Cấp càng cao thì vàng tự sinh ra càng nhanh.",
  treasury: "Nơi cất vàng. Đầy kho thì vàng làm thêm sẽ bị mất, nên hãy nâng cấp để chứa được nhiều hơn.",
};

export const TEXT = {
  gold: "Vàng",
  knowledge: "Điểm Tri Thức",
  combo: "Combo",
  level: "Cấp",
  resumeChallenge: "Tiếp tục thử thách",
  inChallenge: "Đang làm thử thách",
  needTownHall: "Cần nâng Tòa Thị Chính",
  challenge: "Thử thách",
  upgrade: "Nâng cấp",
  goldUnit: "vàng",
  close: "Đóng",
  study: "Vào học",
  rate: "Vàng mỗi giờ",
  capacity: "Sức chứa",
} as const;

export const FULL = 100;
export const HOUR_MS = 3_600_000;
export const TICK_MS = 1000;

/** Tăng ít hơn mức này là vàng tự sinh từng chút, không cần làm người chơi chú ý. */
export const MIN_GAIN = 2;
