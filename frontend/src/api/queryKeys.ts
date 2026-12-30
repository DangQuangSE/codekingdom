/** Khóa cache dùng chung, để các feature làm mới dữ liệu của nhau mà không import lẫn nhau. */
export const queryKeys = {
  session: ["session"],
  kingdom: ["kingdom"],
  skills: ["skills"],
} as const;
