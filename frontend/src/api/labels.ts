import type { Building, Question } from "./client";

/** Tên tiếng Việt của các mã trong API, dùng chung cho nhiều feature. */
export const SKILL_NAMES: Record<Question["skill"], string> = {
  python_types: "Kiểu dữ liệu",
  python_functions: "Hàm và phạm vi biến",
  python_classes: "Lớp và đối tượng",
  python_iterators: "Iterator và generator",
  sql_join: "JOIN",
  sql_group_by: "GROUP BY",
  sql_null: "Xử lý NULL",
  sql_window: "Window function",
};

export const BUILDING_NAMES: Record<Building["name"], string> = {
  town_hall: "Tòa Thị Chính",
  academy: "Học Viện",
  treasury: "Kho Báu",
};

export const DIFFICULTY_NAMES: Record<Question["difficulty"], string> = {
  EASY: "Dễ",
  MEDIUM: "Vừa",
  HARD: "Khó",
};
