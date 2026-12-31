export const REFUSALS = {
  ATTEMPT_NOT_FOUND: { status: 404, message: "Không tìm thấy câu hỏi." },
  BATTLE_NOT_FOUND: { status: 404, message: "Không tìm thấy trận Boss này." },
  BATTLE_OVER: { status: 409, message: "Trận Boss đã kết thúc." },
  CHALLENGE_OPEN: { status: 409, message: "Hãy hoàn thành thử thách trước." },
  CHALLENGE_REQUIRED: { status: 409, message: "Cần vượt qua chuỗi câu hỏi để nâng cấp." },
  LEVEL_CAPPED: { status: 409, message: "Hãy nâng cấp Tòa Thị Chính trước." },
  NOT_ENOUGH_GOLD: { status: 409, message: "Không đủ vàng để nâng cấp." },
  NOT_ENOUGH_KNOWLEDGE: { status: 409, message: "Không đủ Điểm Tri Thức để mở kỹ năng." },
  NOT_SIGNED_IN: { status: 401, message: "Hãy bắt đầu chơi." },
  SKILL_ALREADY_UNLOCKED: { status: 409, message: "Bạn đã mở kỹ năng này rồi." },
  USERNAME_TAKEN: { status: 409, message: "Tên đăng nhập này đã có người dùng." },
  WRONG_CREDENTIALS: { status: 403, message: "Tên đăng nhập hoặc mật khẩu không đúng." },
} as const;

export const CHALLENGE = { total: 5, pass_mark: 4 } as const;
export const BATTLE = {
  health: 100,
  hitMs: 12_000,
  hitDamage: 5,
  damage: { EASY: 10, MEDIUM: 15, HARD: 20 },
  reward: { gold_earned: 100, gold_lost: 0, knowledge_earned: 5 },
} as const;
export const MOCK_REWARD = { gold_earned: 10, knowledge_earned: 1 } as const;
export const REVIEWS_TO_PATCH = 3;
export const DAY_MS = 86_400_000;
export const STARTING_TEXT = "Đang bật API giả…";
