import type { Building } from "../../api/client";

export const BUILDING_NAMES: Record<Building["name"], string> = {
  town_hall: "Tòa Thị Chính",
  academy: "Học Viện",
  treasury: "Kho Báu",
};

export const TEXT = {
  title: "Thành trì",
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
} as const;

export const HOUR_MS = 3_600_000;
export const TICK_MS = 1000;
