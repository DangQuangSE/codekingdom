from pathlib import Path

TOPIC_FILE = Path("generator/retrieval/topics.toml")

# Khuôn câu truy vấn mà model embedding đã được huấn luyện cùng. Đoạn tài liệu thì để nguyên.
QUERY = "Instruct: Given a topic, retrieve documentation passages that explain it\nQuery: {topic}"

SHOWN_RESULTS = 20
RESULT = "{score:.2f}  {skill}: {topic}\n      {title}  {source}\n"
