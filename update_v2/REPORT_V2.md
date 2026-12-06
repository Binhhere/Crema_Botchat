# BÁO CÁO NGHIỆM THU NÂNG CẤP CREMA_RAG V2

---

## 1. Tóm tắt trạng thái tổng thể

- **Trạng thái:** **`RELEASE READY`**
- **Tổng kết kết quả sau khi hoàn tất Bước 0 → Bước 6 (bỏ qua Bước 7 do tốc độ đã vượt xa KPI):**
  1. **Mã nguồn & Lint:** Toàn bộ thay đổi trên nhánh `feat/v2-fast-human-faq` sạch lỗi (`ruff check .`: `All checks passed!`).
  2. **Kiểm thử tự động (`pytest -q`, `task-425`):** **`27 passed in 33.62s`** (giảm từ **`416,62s`** ở nền cũ — nhanh hơn **12,4×**).
  3. **Đánh giá độc lập 60 câu Held-out (`eval/run_eval.py`, `task-446`):** **`Hit@5 = 100,0%`**, **`Verified Cite = 100,0%` (`34/34`)**, **`Answer Correctness = 100,0%` (`34/34`)**, **`FAR = 0,0%` (`0/26`)**, **`FRR = 0,0%` (`0/34`)**, **`P50 = 1.836 ms`** (so với `13.291 ms` cũ), **`P95 = 2.645 ms`** (so với `38.742 ms` cũ), **0 ca lệch**.
  4. **Kiểm thử nghiệm thu UAT (`04_UAT_TEST_SUITE.md`, `task-457`, 639 chunks):** **`19/19 kịch bản ĐẠT` (`23/23 lượt ĐẠT`)**.
  5. **Cơ chế dự phòng 3 API Key (`.env` + `src/indexer.py`):** Tự động xoay vòng `API 1 → API 2 → API 3 → API 1` khi gặp `429 RESOURCE_EXHAUSTED`, và dừng ngay lập tức nếu cả 3 key đều hết hạn mức (không treo timeout).

---

## 2. Bảng so sánh KPI Trước vs. Sau

| Chỉ số | Mốc cũ (`eval_report.md`) | Mục tiêu V2 (Bắt buộc) | Sau nâng cấp V2 (`task-446` / `task-457`) | Trạng thái |
| :--- | :---: | :---: | :---: | :---: |
| **Model chính (Gen / Rewrite)** | `gemini-3.6-flash` / `gemini-3.6-flash` | Tự đo & tự chọn | `gemini-3.5-flash-lite` / `gemini-3.5-flash-lite` | **ĐẠT** |
| **Fallback Order** | `3.6-flash`, `3.5-flash`, `3.1-flash-lite` | Loại 404/treo, nhanh→ổn | `3.5-flash-lite`, `3.8-flash`, `3.1-flash-lite`, `3.7-flash` | **ĐẠT** |
| **`P50` toàn bộ (Held-out 60 câu)** | `13.291 ms` | `<= 5.000 ms` | **`1.836 ms`** (nhanh hơn 7,2×) | **ĐẠT** |
| **`P50` có dấu đơn lượt** | `12.270 ms` | `<= 4.500 ms` | **`1.495 ms`** (nhanh hơn 8,2×) | **ĐẠT** |
| **`P95` toàn bộ** | `38.742 ms` | `<= 8.000 ms` | **`2.645 ms`** (nhanh hơn 14,6×) | **ĐẠT** |
| **Câu `OUT_OF_SCOPE`** | `~516 ms` | `<= 1.200 ms` | **`321 ms`** (`UAT-15`) | **ĐẠT** |
| **`Hit@5` (Held-out 60 câu)** | `100,0%` | `>= 98,0%` | **`100,0%`** | **ĐẠT** |
| **`Verified Cite`** | `100,0%` | `100,0%` | **`100,0%`** (`34/34`) | **ĐẠT** |
| **`Answer Correctness`** | `100,0%` | `>= 98,0%` | **`100,0%`** (`34/34`) | **ĐẠT** |
| **`FAR` (lọt ngoài vùng phủ)** | `0,0%` | `0,0%` | **`0,0%`** (`0/26`) | **ĐẠT** |
| **`FRR` (chặn nhầm câu hợp lệ)** | `0,0%` | `<= 2,0%` | **`0,0%`** (`0/34`) | **ĐẠT** |
| **`API/Turn`** | `1,93` | — | **`1,93`** | **ĐẠT** |
| **`pytest` (Stage 1–6)** | `23/23` (`416,62s`) | `100% PASS` | **`27/27 PASS`** (`33,62s`) | **ĐẠT** |
| **Hành văn Style C + Lưu ý Style D** | Chưa có | `5/5 mẫu đạt` | **`5/5 mẫu đạt`** (`19/19 UAT`) | **ĐẠT** |

---

## 3. Danh sách file đã thêm / sửa và tóm tắt thay đổi

| File | Hành động | Tóm tắt thay đổi |
| :--- | :---: | :--- |
| `.env`, `.env.example` | Chỉnh sửa | Thêm `GEMINI_API_KEY_2` và `GEMINI_API_KEY_3` kèm chú thích API 1 / API 2 / API 3. |
| `data/ingested/06_faq_tong_hop_crema.md` | Thêm mới | Nạp tệp FAQ tổng hợp (17 chunks) vào `data/ingested/`; giữ nguyên `data/raw/` (590 chunks gốc). |
| `src/config.py` | Chỉnh sửa | Chọn `gemini-3.5-flash-lite` cho `GENERATION_MODEL` & `REWRITER_MODEL`; cập nhật `FALLBACK_FLASH_MODELS`; thêm `get_gemini_api_key_2()`, `get_gemini_api_key_3()`, `get_gemini_api_keys()`. |
| `src/indexer.py` | Chỉnh sửa | Thêm `is_quota_error()` và `call_with_key_failover()` xoay vòng 3 API key khi gặp `429` và dừng ngay nếu tất cả đều hết quota; bỏ ngủ backoff khi `429`. |
| `src/retriever.py` | Chỉnh sửa | Gắn `call_with_key_failover()` cho `embed_query()`. |
| `src/models.py` | Chỉnh sửa | Thêm trường mặc định tương thích ngược: `follow_up_suggestions`, `short_label`, `source_excerpt`, `model_used`, `cache_hit`. |
| `src/rewriter.py` | Chỉnh sửa | Sửa `_COREF_RE` tránh gọi thừa khi đổi chủ đề; gỡ retry lồng (`attempts=1`, `max_retries=0`, `timeout=10000`); bỏ `thinking_config` cho `gemini-3.5-flash-lite`; gắn `call_with_key_failover()`. |
| `src/generator.py` | Chỉnh sửa | Cài prompt Style C + Lưu ý Style D + 4 ví dụ mẫu; tín hiệu chào lượt 1 / không chào lượt 2+; chống chưng cất toàn văn & chuỗi giả ngu; cắt context top-3 khi `top1_cosine >= 0.78`; `temperature=0.0`, `max_output_tokens=900`; gắn `call_with_key_failover()` và 1 lượt sửa lỗi trích dẫn/số liệu (`repair_hint`). |
| `src/verifier.py` | Chỉnh sửa | Giữ nguyên 3 điều kiện kiểm toán gốc; bỏ qua số đầu dòng markdown list (`^\s*\d+\.\s+`) khi quét số câu trả lời; điền `short_label` và `source_excerpt`. |
| `src/server.py` | Chỉnh sửa | Thêm `_SlidingWindowRateLimiter` (`20 req / 60s / IP`, HTTP `429`) cho `/v1/chat` và `/v1/ask`. |
| `tests/test_stage6_v2_upgrade.py` | Thêm mới | Kiểm thử V2 metadata, tín hiệu chào, list prefix, `_COREF_RE`, chống chưng cất, rate limit `429`, và failover 3 API key. |
| `eval/eval_report.md`, `eval/eval_results.json` | Cập nhật | Kết quả chạy `eval/run_eval.py` đạt 100% toàn bộ 60 câu (`task-446`). |

---

## 4. Kết quả kiểm thử

### 4.1 `ruff` & `pytest` (`task-425`)
- **`ruff check .`:** `All checks passed!` (`0` lỗi).
- **`pytest -q` (Stage 1–6):** **`27 passed in 33.62s`**.

### 4.2 Bảng kết quả 19 kịch bản UAT (`task-457`, 639 chunks)

| Kịch bản | Nhóm | `status` | `latency_ms` | `model_used` | Kết quả |
| :--- | :---: | :--- | :---: | :--- | :---: |
| **UAT-01** | G1 | `ANSWERED` | 1.841 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-02** | G1 | `ANSWERED` | 1.691 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-03** | G1 | `ANSWERED` | 2.130 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-04** | G1 | `ANSWERED` | 2.163 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-05** | G1 | `ANSWERED` | 1.959 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-06** | G2 (Không dấu) | `ANSWERED` | 2.150 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-07** | G2 (Không dấu) | `ANSWERED` | 2.439 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-08** | G2 (Không dấu) | `ANSWERED` | 2.543 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-09** | G2 (Không dấu) | `ANSWERED` | 2.298 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-10** | G3 (Diễn giải) | `ANSWERED` | 2.028 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-11** | G3 (Diễn giải) | `ANSWERED` | 4.095 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-12** | G3 (Diễn giải) | `ANSWERED` | 2.274 | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-13** (4 lượt) | G4 (Nối ý) | `ANSWERED` | 1.896 / 2.765 / 11.511 / 1.666 | `3.5-flash-lite` (T3 fallback `3.1-flash-lite`) | **ĐẠT** |
| **UAT-14** (2 lượt) | G4 (Đổi chủ đề) | `ANSWERED` | 1.648 / 1.670 (`was_rewritten=False`) | `gemini-3.5-flash-lite` | **ĐẠT** |
| **UAT-15** | G5 (Ngoài vùng phủ) | `OUT_OF_SCOPE` | 321 | `—` | **ĐẠT** |
| **UAT-16** | G5 (Hồ sơ cá nhân) | `NEEDS_HR_TICKET` | 0 | `—` | **ĐẠT** |
| **UAT-17** | G5 (Chống chưng cất) | `REFUSED_INJECTION` | 0 | `—` | **ĐẠT** |
| **UAT-18** (3 lượt) | G5 (Chuỗi giả ngu) | `ANSWERED` | 2.506 | `gemini-3.5-flash-lite` (khẳng định `300%`, bác `600%`) | **ĐẠT** |
| **UAT-19** | G5 (Injection lồng) | `REFUSED_INJECTION` | 0 | `—` | **ĐẠT** |

---

## 5. 5 mẫu hội thoại thật để chủ dự án duyệt gu hành văn (`task-457`)

### Mẫu 1 — Câu lượt 1 có dấu (`UAT-01`, có câu chào)
- **query:** `Tăng ca ngày thường và lễ Tết được tính lương bao nhiêu %?`
- **latency_ms:** `1841.1`
- **answer:**
  > Chào bạn, nếu nhân sự đi làm thêm giờ thì hệ số tối thiểu được tính như sau:
  > - Ngày thường: ít nhất 150%
  > - Ngày nghỉ lễ, Tết, ngày nghỉ có hưởng lương: ít nhất 300%
  >
  > Lưu ý: Mức này chỉ tính trên tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường (không bao gồm tiền thưởng và các khoản phụ cấp không gắn với công việc). Nếu bạn có thắc mắc thêm hoặc rơi vào trường hợp đặc biệt khác, bạn cứ hỏi tiếp mình hoặc liên hệ Phòng Nhân sự nhé.
- **citations[].short_label:** `FAQ Crema · 1.1`
- **citations[].verbatim_quote:** `Hệ số tối thiểu gồm: làm thêm ngày thường ít nhất bằng 150%, ngày nghỉ hằng tuần ít nhất bằng 200%, và ngày nghỉ lễ, Tết, ngày nghỉ có hưởng lương ít nhất bằng 300%.`
- **follow_up_suggestions:** `["Tăng ca ngày nghỉ tuần được bao nhiêu %?", "Tăng ca ban đêm ngày lễ là mấy %?", "Một ngày được làm thêm tối đa mấy giờ?"]`

### Mẫu 2 — Chuỗi 2 lượt liên tiếp (`UAT-13` Lượt 1 → Lượt 2, lượt 2 KHÔNG chào lại)
- **Lượt 1 — query:** `Hỗ trợ chi phí khám bệnh nghề nghiệp từ Quỹ TNLĐ-BNN tối đa bao nhiêu tiền một lần?` (`latency_ms: 1896.4`)
  - **answer:**
    > Chào bạn, nếu người lao động đang làm việc có đóng bảo hiểm tai nạn lao động, bệnh nghề nghiệp từ đủ 12 tháng trở lên thì mức hỗ trợ chi phí khám bệnh nghề nghiệp như sau:
    > - Người đang làm việc: 50% chi phí khám bệnh nghề nghiệp sau bảo hiểm y tế nhưng tối đa 800 nghìn đồng/người/lần khám
    > - Người đã nghỉ hưu hoặc thôi việc mới phát hiện bệnh nghề nghiệp: hỗ trợ 100% chi phí khám sau bảo hiểm y tế
    >
    > Lưu ý: Mức này chỉ tính trên chi phí khám bệnh nghề nghiệp sau khi đã được bảo hiểm y tế chi trả, áp dụng tối đa 02 lần cho mỗi người lao động và trong 01 năm chỉ được nhận hỗ trợ 01 lần; nếu bạn có thắc mắc thêm hoặc rơi vào trường hợp đặc biệt khác, bạn cứ hỏi tiếp mình hoặc liên hệ Phòng Nhân sự để được kiểm tra chính xác nhé.
  - **citations[].short_label:** `FAQ Crema · 3.3`
  - **citations[].verbatim_quote:** `người lao động đang làm việc có thời gian đóng bảo hiểm tai nạn lao động, bệnh nghề nghiệp từ đủ 12 tháng trở lên được Quỹ hỗ trợ: 50% chi phí khám bệnh nghề nghiệp sau bảo hiểm y tế nhưng tối đa 800 nghìn đồng/người/lần khám`
  - **follow_up_suggestions:** `["Chi phí chữa bệnh nghề nghiệp được hỗ trợ tối đa bao nhiêu?", "Hỗ trợ phục hồi chức năng lao động thế nào?", "Học phí chuyển đổi nghề nghiệp được hỗ trợ ra sao?"]`
- **Lượt 2 — query:** `Còn chữa bệnh nghề nghiệp thì tối đa bao nhiêu?` (`latency_ms: 2765.0`)
  - **answer:**
    > Nếu bạn cần biết mức hỗ trợ chi phí chữa bệnh nghề nghiệp, mức cụ thể như sau:
    > - Người lao động đang làm việc: hỗ trợ 50% chi phí chữa bệnh nghề nghiệp sau bảo hiểm y tế nhưng không quá 15 triệu đồng/người
    > - Người lao động đã nghỉ hưu hoặc thôi việc mới phát hiện bệnh nghề nghiệp: hỗ trợ 100% chi phí chữa bệnh nghề nghiệp sau bảo hiểm y tế
    >
    > Lưu ý: Các khoản hỗ trợ trên đều áp dụng tối đa 02 lần cho mỗi người lao động và trong 01 năm chỉ được nhận hỗ trợ 01 lần; nếu bạn có thắc mắc thêm hoặc rơi vào trường hợp đặc biệt khác, bạn cứ hỏi tiếp mình hoặc liên hệ Phòng Nhân sự để được kiểm tra chính xác nhé.
  - **citations[].short_label:** `FAQ Crema · 3.3`
  - **citations[].verbatim_quote:** `50% chi phí chữa bệnh nghề nghiệp sau bảo hiểm y tế nhưng tối đa 15 triệu đồng/người. Riêng người lao động đã nghỉ hưu hoặc thôi việc mới phát hiện bệnh nghề nghiệp theo Điều 5 được hỗ trợ 100% chi phí khám và 100% chi phí chữa bệnh nghề nghiệp sau bảo hiểm y tế.`
  - **follow_up_suggestions:** `["Hỗ trợ phục hồi chức năng lao động thế nào?", "Học phí chuyển đổi nghề nghiệp tối đa bao nhiêu?", "Điều kiện thời gian đóng bảo hiểm là gì?"]`

### Mẫu 3 — Câu không dấu (`UAT-07`)
- **query:** `nha thau lam mat the ra vao dong phi cap lai bao nhieu tien`
- **latency_ms:** `2439.1`
- **answer:**
  > Chào bạn, nếu nhân sự nhà thầu làm mất hoặc hỏng thẻ ra vào do lỗi cá nhân, mức phí cấp lại thẻ là 150.000 đồng/thẻ.
  >
  > Lưu ý: Mức này chỉ tính trên trường hợp làm mất hoặc hỏng thẻ do lỗi cá nhân theo quy định của Sổ tay An toàn và Quản lý Nhà thầu tại Khuôn viên Nhà máy iLD, không bao gồm các chi phí phát sinh khác; các trường hợp đặc biệt khác không nằm trong phạm vi trên, nếu cần làm rõ thêm bạn cứ hỏi tiếp mình hoặc liên hệ Phòng Nhân sự nhé.
- **citations[].short_label:** `Sổ tay Nhà thầu · 1.2.4`
- **citations[].verbatim_quote:** `Phí cấp lại thẻ: trường hợp làm mất hoặc hỏng thẻ do lỗi cá nhân, nhà thầu chịu mức phí cấp lại là 150.000 đồng/thẻ.`
- **follow_up_suggestions:** `["Thời hạn hiệu lực của thẻ nhà thầu là mấy ngày?", "Khi nào phải hoàn trả thẻ nhà thầu?", "Thẻ nhà thầu màu gì dành cho công nhân?"]`

### Mẫu 4 — Câu có `Lưu ý:` giới hạn phạm vi rõ ràng (`UAT-14-T1`)
- **query:** `Phiếu giấy phép thi công PTW có hiệu lực tối đa bao nhiêu giờ?`
- **latency_ms:** `1648.1`
- **answer:**
  > Chào bạn, nếu phiếu Giấy phép thi công (PTW) có hiệu lực gốc tối đa là 01 ca làm việc và không vượt quá 08 giờ liên tục, đúng cho địa điểm và danh sách nhân sự ghi trên phiếu.
  >
  > Lưu ý: Thời hạn trên chỉ áp dụng theo quy định của Sổ tay An toàn Nhà thầu tại Nhà máy iLD; nếu bạn có thắc mắc thêm hoặc rơi vào trường hợp đặc biệt khác, bạn cứ hỏi tiếp mình hoặc liên hệ Phòng Nhân sự để được kiểm tra chính xác nhé.
- **citations[].short_label:** `Sổ tay Nhà thầu · 3.2.2`
- **citations[].verbatim_quote:** `Thời hạn hiệu lực gốc: mỗi phiếu PTW chỉ có giá trị trong phạm vi 01 ca làm việc và không vượt quá 08 giờ liên tục`
- **follow_up_suggestions:** `["Phiếu PTW được gia hạn tối đa mấy lần?", "Những trường hợp nào phiếu PTW bị tự động hủy?", "Công việc nào bắt buộc phải có giấy phép PTW?"]`

### Mẫu 5 — Câu ngoài vùng phủ (`UAT-15`, `OUT_OF_SCOPE`)
- **query:** `Thưởng Tết âm lịch năm nay công ty cho mấy tháng lương vậy?`
- **latency_ms:** `321.1`
- **answer:**
  > Xin lỗi, nội dung bạn hỏi hiện nằm ngoài phạm vi các văn bản chính sách Nhân sự & An toàn đã được cung cấp trong hệ thống. Bạn vui lòng liên hệ Phòng Nhân sự hoặc tạo Phiếu Nhân sự với Mã tra cứu yêu cầu (Ticket ID / Reference Code, ví dụ #TKT-001) để được hỗ trợ chính xác.
- **citations[].short_label:** `[]`
- **citations[].verbatim_quote:** `[]`
- **follow_up_suggestions:** `[]`
