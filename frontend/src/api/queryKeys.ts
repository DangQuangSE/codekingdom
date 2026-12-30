/** Khóa cache dùng chung, để các feature làm mới dữ liệu của nhau mà không import lẫn nhau. */
export const queryKeys = {
  session: ["session"],
  kingdom: ["kingdom"],
  skills: ["skills"],
  reviews: ["reviews"],
  battle: ["battle"],
} as const;

/** Mọi thứ thay đổi sau khi người chơi trả lời một câu. */
export const progressKeys = [
  queryKeys.kingdom,
  queryKeys.skills,
  queryKeys.reviews,
  queryKeys.battle,
] as const;
