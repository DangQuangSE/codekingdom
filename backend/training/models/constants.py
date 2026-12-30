AVERAGE_NAME = "Tỷ lệ đúng trung bình"
ELO_NAME = "Elo"
LOGISTIC_NAME = "Logistic regression"
DEEP_NAME = "Deep Knowledge Tracing"

# Số lượt giả định ở mức trung bình chung, để câu ít người làm không có tỷ lệ 0 hay 1.
PRIOR_ANSWERS = 5

FOLDS = 5
RIDGE = 1.0
MAX_STEPS = 50
TOLERANCE = 1e-8

DEEP_SEED = 2026
HIDDEN_SIZE = 100
DROPOUT = 0.2
LEARNING_RATE = 1e-3
BATCH_SIZE = 32
MAX_EPOCHS = 50
# Dừng khi tập kiểm định không tốt hơn sau chừng này vòng.
PATIENCE = 3
VALIDATION_SHARE = 0.1
# Chuỗi dài hơn được cắt khi huấn luyện, để một người học không chiếm cả lô.
MAX_TRAINING_LENGTH = 200
