CHAT_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "qwen3.5:9b"

# Tính cả thời gian nạp model và chờ đến lượt.
REPLY_LIMIT_SECONDS = 900
# Khớp với OLLAMA_NUM_PARALLEL. Card 12 GB đủ chỗ cho chừng này ngữ cảnh cùng lúc.
PARALLEL_QUESTIONS = 4
CONTEXT_TOKENS = 14_336
MAX_REPLY_TOKENS = 12_288
FINISHED = "stop"

NOT_RUNNING = "Không gọi được LLM ở {url}. Hãy bật Ollama trước, cách bật có trong README."
UNFINISHED_REPLY = "câu trả lời của LLM bị cắt giữa chừng"
