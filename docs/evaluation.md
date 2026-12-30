# So sánh model dự đoán

Viết để điền bốn dòng đầu của bảng ở mục 4.5 trong [game-design.md](game-design.md). Code nằm ở `backend/training/`, chạy trên
máy cá nhân, không có trên server.

## Lấy dữ liệu

Dùng [ASSISTments 2009-2010, bản Skill builder](https://sites.google.com/site/assistmentsdata/home/2009-2010-assistment-data/skill-builder-data-2009-2010).

1. Đọc điều khoản trên trang đó trước khi tải. Không đưa dữ liệu vào repo hay gửi cho người khác.
2. Tải bản **corrected**. Các bản cũ có dòng trùng, làm AUC cao giả.
3. Lưu thành `backend/data/assistments_2009_2010.csv`. Git bỏ qua thư mục này.

Khi công bố kết quả, ghi địa chỉ trang trên và trích dẫn: Feng, M., Heffernan, N.T., & Koedinger, K.R. (2009). Addressing
the assessment challenge in an Intelligent Tutoring System that tutors as it assesses. *User Modeling and User-Adapted
Interaction*, 19, 243-266.

## Chạy

```bash
cd backend && uv run python -m training.evaluation.command
```

Lệnh in ra bảng AUC và log loss. Chép số vào mục 4.5.

## Cách đo

- 20% người học vào tập test, chọn theo hạt giống cố định. Không ai ở cả hai tập.
- Dự đoán lượt thứ i chỉ dùng các lượt trước đó. Có test đổi các lượt sau và kiểm tra dự đoán trước không đổi.
- Bỏ câu gợi ý từng bước, dòng trùng và dòng không có kỹ năng.

| Model | Cách dự đoán |
|---|---|
| Tỷ lệ đúng trung bình | Tỷ lệ đúng của từng câu trong tập train |
| Elo | Công thức và hằng số của game (`oracle/elo.py`). Độ khó học từ tập train, trình độ cập nhật sau mỗi lượt |
| Logistic regression | Số lần đúng, sai theo kỹ năng và tổng, khoảng cách từ lần ôn trước, tỷ lệ đúng của câu và kỹ năng |
| Deep Knowledge Tracing | LSTM đọc chuỗi kỹ năng và kết quả, đoán kỹ năng kế tiếp. Không thấy câu cụ thể, chỉ thấy kỹ năng |

DKT chạy bằng PyTorch bản CPU. 10% người học của tập train dùng làm tập kiểm định để biết lúc dừng, tập test không dùng vào
việc này. Hạt giống cố định, nên chạy lại trên cùng một máy cho cùng kết quả.

## Hạn chế

- Dữ liệu là môn toán, nên kết quả chỉ so sánh phương pháp. Không dùng model này trong game.
- File không có giờ trả lời. Khoảng cách ôn tập tính bằng số lượt ở giữa.
- Câu gắn nhiều kỹ năng được tính là một kỹ năng riêng.
