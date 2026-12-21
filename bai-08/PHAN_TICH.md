# PHÂN TÍCH & THIẾT KẾ — COOLMATE STOCK LEDGER CLI

## 1. Input / Output & Xử lý Edge Cases

### Quy tắc chuẩn hóa & kiểm tra
- **Mã SKU**: `strip().upper()`. Hợp lệ khi độ dài 3–15 ký tự, chỉ gồm chữ ASCII (`A-Z`), chữ số (`0-9`) và dấu gạch ngang (`-`).
- **Dòng hàng (`SKU xSỐ`)**: tách theo `x` (không phân biệt hoa thường, có thể có khoảng trắng quanh `x`), số lượng nguyên trong `[1, 10000]`. Sai định dạng báo `Dòng hàng sai dạng: <dòng>`.

| Chức năng | Input | Output thường | Edge cases / Bẫy |
| :--- | :--- | :--- | :--- |
| **1. Tra tồn** | Mã SKU | `<SKU>: tồn <qty>` | **Bẫy 1:** Tồn `0` vẫn in `<SKU>: tồn 0`.<br>**Bẫy 2:** Chưa có -> `Không có mã <SKU>`.<br>**Bẫy 5:** SKU sai -> báo lỗi. |
| **2. Nhập kho** | Dòng `SKU xSỐ` | `Đã nhập <qty> <SKU>. Tồn: <new_qty>` | **Bẫy 2:** Mã mới tạo tồn `<qty>`.<br>**Bẫy 5:** Sai dòng hàng -> `Dòng hàng sai dạng: <dòng>`. |
| **3. Xuất kho** | Dòng `SKU xSỐ` | `Đã xuất <qty> <SKU>. Tồn: <new_qty>` | **Bẫy 1 & 2:** Không có mã -> `Không có mã <SKU>`; tồn `< qty` -> `Không đủ tồn kho cho <SKU>`. |
| **4. Đổi giải pháp** | Chọn `1` (`StockV1`) hoặc `2` (`StockV2`) | Đổi sổ tồn, giữ nguyên mọi `(sku, qty)` | **Bẫy 3:** Chuyển qua lại giữa V1 và V2 không mất mã hay sai lệch tồn. |
| **5. Đo** | `n` in `{2000, 4000, 8000}` | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` | **Bẫy 4:** Dựng dữ liệu ngoài phần đo; `StockV2` tự rehash khi `load_factor > 0.75`. |
| **6. Thoát** | `6` | Thoát CLI an toàn | Menu chính / menu phụ sai -> báo lỗi và in lại menu. |

## 2. Hai giải pháp & Hình dữ liệu

### Giải pháp 1 (`StockV1`) — List các cặp `[sku, qty]`
- **Ý tưởng**: Duyệt tuyến tính `self._items` để tìm `sku`.
- **Số cặp duyệt mỗi thao tác**: $O(m)$ trung bình & tệ nhất ($m$ là số SKU).

### Giải pháp 2 (`StockV2`) — Bảng băm chaining tự cài (không dùng `dict`, `set`)
- **Ý tưởng**: Mảng `buckets` gồm `capacity` ô (khởi tạo `8`), mỗi ô chứa list các bucket `[sku, qty]`. Hàm băm `fnv1a` / polynomial rolling hash modulo `capacity`. Khi `(size + 1) / capacity > 0.75`, cấp phát mảng mới `capacity * 2` và chèn lại toàn bộ cặp.
- **Số cặp duyệt mỗi thao tác**: $O(1 + \alpha)$ trung bình với $\alpha \le 0.75$; $O(m)$ tệ nhất.

### Hình dữ liệu sau khi tạo kho mẫu (6 mã)
- **`StockV1`**: `[["AT-BASIC-M", 120], ["QN-SHORT-L", 45], ...]`
- **`StockV2` (8 ô)**:
  - Ô `0..7`: mỗi ô là list các `[sku, qty]` băm vào ô đó (ví dụ ô `3`: `[["AT-BASIC-M", 120]]`, các ô trống là `[]`).

## 3. Luồng chương trình (Mã giả)

```text
store = make_store()
ledger = StockV1(store.pairs())   # hoặc StockV2
LOOP:
    in menu 1..6
    chon = input(...).strip()
    1: parse sku -> in qty hoặc Lỗi: Không có mã <sku>
    2: parse line -> add(sku, qty) -> in Đã nhập ...
    3: parse line -> take(sku, qty) -> in Đã xuất ...
    4: menu phụ (1: StockV1, 2: StockV2) -> chuyển ledger giữ nguyên pairs()
    5: bench(SIZES) -> in bảng ms
    6: BREAK
4. Bảng so sánh 5 tiêu chí & Kết luậnLưu ý: Số liệu dưới đây là số tham chiếu từ đề (Python 3.13); cập nhật lại bằng kết quả chạy thực tế trên máy bạn.Tiêu chíStockV1 (list)StockV2 (hash chaining tự cài)Tra / nhập / xuất (n=2000)~194.3 ms~9.5 msTra / nhập / xuất (n=4000)~808.0 ms~20.9 msTra / nhập / xuất (n=8000)~3184.3 ms~43.2 msBộ nhớGọn, ít overheadThêm mảng bucket rỗng (tối đa ~25% khi rehash)Độ phức tạp mở rộng (100k mã)Rất chậm ($O(n^2)$ theo khối lượng)Nhanh, đạt mục tiêu < 3sChọn giải pháp cho CLI: StockV2 vì độ trễ thấp và ổn định khi số SKU tăng theo mùa.Nếu được dùng dict của Python: Chọn dict (C-level hash table, tối ưu bộ nhớ và tốc độ hơn chaining thuần Python), chỉ tự cài StockV2 khi phục vụ mục đích học tập/thiết kế hoặc ràng buộc cấm dùng dict.
