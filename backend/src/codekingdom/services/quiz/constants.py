from codekingdom.services.errors import ErrorMessage

MAX_CANDIDATES = 2000
MAX_SHOWN_REVIEWS = 50

NO_QUESTIONS = ErrorMessage("NO_QUESTIONS", "Học Viện chưa có câu hỏi nào.")
ATTEMPT_NOT_FOUND = ErrorMessage("ATTEMPT_NOT_FOUND", "Không tìm thấy câu hỏi này.")
ALREADY_ANSWERED = ErrorMessage("ALREADY_ANSWERED", "Bạn đã trả lời câu này rồi.")
