from codekingdom.services.errors import ErrorMessage

CHALLENGE_REQUIRED = ErrorMessage(
    "CHALLENGE_REQUIRED", "Cần vượt qua chuỗi câu hỏi để nâng Tòa Thị Chính."
)
CHALLENGE_OPEN = ErrorMessage("CHALLENGE_OPEN", "Hãy hoàn thành thử thách Tòa Thị Chính trước.")
LEVEL_CAPPED = ErrorMessage("LEVEL_CAPPED", "Hãy nâng cấp Tòa Thị Chính trước.")
LEVEL_CHANGED = ErrorMessage("LEVEL_CHANGED", "Công trình đã đổi cấp, hãy xem lại rồi thử lại.")
NOT_ENOUGH_GOLD = ErrorMessage("NOT_ENOUGH_GOLD", "Không đủ vàng để nâng cấp.")
