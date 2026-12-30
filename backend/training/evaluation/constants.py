# Dự đoán đúng 0 hoặc 1 mà sai thì log loss vô hạn.
SMALLEST_PROBABILITY = 1e-6

NO_DATA = "Chưa có {path}. Cách lấy dữ liệu nằm ở docs/evaluation.md.\n"
SUMMARY = "{learners} người học trong tập test, {answers} lượt trả lời.\n\n"
TABLE_HEADER = "| Model | AUC | Log loss |\n|---|---|---|\n"
TABLE_ROW = "| {name} | {auc:.4f} | {log_loss:.4f} |\n"
