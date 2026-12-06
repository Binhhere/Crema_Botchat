# KHÓA AN TOÀN & QUY TẮC BẤT KHẢ XÂM PHẠM (RULES & GUARDRAILS)

> Vi phạm bất kỳ điều khoản nào dưới đây đều bị coi là **THẤT BẠI**, kể cả khi tốc độ đạt mục tiêu.

---

## 1. Khóa dữ liệu & Kho tài liệu

1. **KHÔNG thêm dữ liệu ngoài 5 tài liệu hiện có:** Chỉ sử dụng đúng thông tin từ 4 tài liệu trong `data/raw/` (`01_nd88_2020`, `02_tt28_2021`, `03_nd145_2020`, `04_nike_cls_2020`) và `eval/extra_05_so_tay_nha_thau.docx`. Không tự bịa chính sách nội bộ (thưởng Tết, tháng 13, BHYT nội bộ...) và không tạo thêm file `TODO` thừa.
2. **TUYỆT ĐỐI KHÔNG đặt `06_faq_tong_hop_crema.md` vào `data/raw/`:**
   - Phải đặt vào `data/ingested/06_faq_tong_hop_crema.md`.
   - Lý do: `tests/test_stage5_server_storage.py` kiểm tra cứng `assert health.json()["total_chunks"] == 590` (với cờ `load_persisted_ingested=False`) và `622` sau khi nạp `extra_05`.
3. **KHÔNG đổi `max_words=450` trong `src/chunker.py`:** Tránh làm sai lệch mốc `590` chunks của bộ test và tránh làm vô hiệu hóa cache embedding trên đĩa.
4. **KHÔNG sửa `src/static/index.html`:** Giao diện thật nằm ở thư mục khác sẽ tích hợp sau. Giữ nguyên `index.html` để không vi phạm bài kiểm tra `GET /` trong `test_stage5_server_storage.py`.

---

## 2. Khóa kiểm thử & Hệ thống phòng thủ (Harness)

5. **KHÔNG sửa, xóa hoặc hạ chuẩn bất kỳ assertion nào có sẵn trong `tests/`:**
   - Chỉ được phép **thêm** test mới (ví dụ `tests/test_stage6_v2_upgrade.py`) để kiểm tra tính năng mới.
   - Mọi test từ Stage 1 đến Stage 5 hiện có phải pass 100% nguyên bản.
6. **KHÔNG thay đổi cấu trúc 5 cột của bảng `crema_faq_backlog` trong `src/storage.py`:**
   - `test_stage5_server_storage.py` assert cứng danh sách cột `["topic_key", "scrubbed_question", "asked_date", "hit_count", "sample_status"]` và `k_anonymity_min_hits == 3`.
   - Nếu ở Bước 7 có dùng SQLite lưu cache, bắt buộc tạo bảng riêng (ví dụ `crema_response_cache`).
7. **KHÔNG tắt hoặc nới lỏng lớp `src/verifier.py`:**
   - Giữ nguyên tuyệt đối 3 điều kiện kiểm toán:
     1. `chunk_id` phải thuộc Top-k candidates đã truy xuất.
     2. `verbatim_quote` phải dài `>= 8 từ` (`MIN_QUOTE_WORDS = 8`) và là chuỗi con hợp lệ của chunk gốc.
     3. Kiểm tra đối chiếu số liệu (`extract_canonical_numbers`): mọi con số trong `answer_friendly` phải xuất hiện trong chunk nguồn hoặc câu hỏi gốc.
   - Ngoại lệ duy nhất được phép sửa trong `verifier.py`: bỏ qua số thứ tự đánh dấu danh sách ở đầu dòng (`^\s*\d+\.\s+`) nếu LLM lỡ dùng list đánh số, để không chặn oan.
8. **Giữ tương thích ngược 100% cho `VerifiedCitation` và `PolicyAnswerResult` (`src/models.py`):**
   - KHÔNG xóa hoặc đổi tên bất kỳ field cũ nào (`display_label` vẫn phải giữ nguyên định dạng có/không có `(Trang X)` như `test_stage3` và `test_stage5` yêu cầu).
   - Mọi field mới (`short_label`, `source_excerpt`, `follow_up_suggestions`, `model_used`, `cache_hit`) đều phải có giá trị mặc định (`default=""` / `default_factory=list`).

---

## 3. Khóa trung thực khi đo đạc & Chống lặp vô hạn

9. **KHÔNG dùng mock/stub để báo cáo P50/P95 hoặc chọn model:**
   - Bước 2 (chọn model) và Bước 6 (đo nghiệm thu) bắt buộc chạy bằng **Gemini API thật** với `GEMINI_API_KEY` trong `.env`.
   - Ghi rõ tên model thực tế đã sinh ra từng câu trả lời (`model_used`).
10. **Chống lách luật & Quy tắc dừng sau 2 vòng lặp:**
    - Không tự ý tăng `timeout` vượt ngưỡng trần để ép test xanh.
    - Không tự ý hạ ngưỡng `TAU_COSINE_REJECT` (0.69) hay `TAU_COSINE_FLOOR` (0.62) nếu không chứng minh được FAR vẫn giữ `0.0%` trên tập calibration & held-out.
    - Nếu cùng một lỗi kẹt quá **2 vòng sửa liên tiếp**, **DỪNG NGAY**, ghi rõ nguyên nhân và log lỗi vào `update_v2/REPORT_V2.md` để chủ dự án quyết định.
