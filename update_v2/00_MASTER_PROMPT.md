# LỆNH TỔNG ĐỂ CHẠY NÂNG CẤP CREMA_RAG (VERSION 2)

> **Vai trò của thư mục `update_v2/`:** Toàn bộ tài liệu trong thư mục này thay mặt chủ dự án chỉ đạo quá trình nâng cấp hệ thống `crema_rag`. Mọi quyết định kỹ thuật, tiêu chuẩn hành văn, khóa an toàn và tiêu chí nghiệm thu đều được quy định cụ thể tại đây.

---

## 1. Thứ tự đọc tài liệu bắt buộc (Đọc hết trước khi sửa bất kỳ dòng code nào)

1. `update_v2/01_RULES_AND_GUARDRAILS.md` — Các khóa an toàn bất khả xâm phạm (đọc kỹ nhất).
2. `update_v2/02_STYLE_GUIDE.md` — Gu hành văn bắt buộc (Style C kết hợp câu lưu ý giới hạn phạm vi của Style D), quy tắc chào lượt 1 / không chào từ lượt 2, cấu trúc `short_label` và `follow_up_suggestions`.
3. `update_v2/03_EXECUTION_PLAN.md` — Lộ trình thực thi tuần tự từ Bước 0 đến Bước 7, đầy đủ nhánh `IF / ELSE`, ngưỡng KPI và luật tự đo – tự chọn model.
4. `update_v2/04_UAT_TEST_SUITE.md` — 19 kịch bản kiểm thử nghiệm thu thực tế (5 nhóm) và tiêu chí ĐẠT / KHÔNG ĐẠT.
5. `update_v2/data/06_faq_tong_hop_crema.md` — Tệp FAQ tổng hợp thuần túy từ 5 tài liệu hiện có để nạp vào `data/ingested/`.
6. Đọc lại `AGENTS.md` và `CONTEXT.md` (nếu có trong thư mục gốc dự án) để tuân thủ quy ước chung của repo.

---

## 2. Cơ chế vận hành Agent (Tự động 1 mạch — Tự test, tự chọn)

- **Chế độ chạy:** Tự động chạy liên tục từ **Bước 0 → Bước 6** (và **Bước 7** CHỈ khi nhánh `IF/ELSE` ở Bước 6 kích hoạt). Không cần dừng lại chờ duyệt giữa chừng trừ khi gặp lỗi bế tắc vượt quá 2 vòng thử.
- **Phân vai Agent (Chống xung đột file):**
  - **1 Main Agent:** Đọc kế hoạch, chỉnh sửa code tuần tự từng bước, kiểm soát git/backup và tổng hợp báo cáo.
  - **Tối đa 1 Subagent độc lập (Eval/Test Runner):** Chỉ chịu trách nhiệm chạy `pytest`, đo benchmark tốc độ model thật ở Bước 2, chạy `eval/run_eval.py` và chạy bộ test 19 kịch bản ở Bước 6 rồi trả số liệu khách quan về cho Main Agent. **Không cho phép nhiều subagent cùng sửa 1 file code.**
- **Nguyên tắc tự chọn model ở Bước 2:** Không đoán bằng cảm tính. Bắt buộc đo thực tế qua Gemini API, loại bỏ model chết/lỗi 404/quá chậm, lọc model đạt chuẩn an toàn rồi tự động chọn model nhanh nhất theo đúng thuật toán chấm điểm trong `03_EXECUTION_PLAN.md`.

---

## 3. Đầu ra bắt buộc sau khi hoàn tất

Tạo tệp báo cáo nghiệm thu duy nhất tại: **`update_v2/REPORT_V2.md`** gồm đủ 5 phần sau:

1. **Tóm tắt trạng thái tổng thể:** `RELEASE READY` hay `BLOCKED` (nêu rõ lý do nếu bị chặn).
2. **Bảng so sánh KPI Trước vs. Sau:**
   - Gồm: `Model chính (Gen / Rewrite)`, `Fallback Order`, `P50 (ms)`, `P95 (ms)`, `Hit@5`, `Verified Cite`, `Answer Correctness`, `FAR`, `FRR`, `API/Turn`.
   - Đối chiếu trực tiếp với mốc cũ trong `eval/eval_report.md` (`P50 = 13291 ms`, `P95 = 38742 ms`).
3. **Danh sách file đã thêm / sửa và tóm tắt thay đổi chính (diff ngắn gọn).**
4. **Kết quả kiểm thử:**
   - Kết quả chạy `pytest` toàn bộ 5 stage (số passed / failed).
   - Bảng kết quả 19 kịch bản UAT trong `04_UAT_TEST_SUITE.md` (kèm `status`, `latency_ms`, `model_used`, `ĐẠT/TRƯỢT`).
5. **5 mẫu hội thoại thật để chủ dự án duyệt gu hành văn:**
   - Gồm ít nhất 1 câu lượt 1 (có câu chào), 1 chuỗi 2–3 lượt liên tiếp (lượt 2+ KHÔNG chào lại), 1 câu không dấu, 1 câu có `Lưu ý:` giới hạn phạm vi rõ ràng, và 1 câu ngoài vùng phủ (`OUT_OF_SCOPE`).
   - In nguyên văn: `query`, `latency_ms`, `answer`, `citations[].short_label`, `citations[].verbatim_quote`, `follow_up_suggestions`.
