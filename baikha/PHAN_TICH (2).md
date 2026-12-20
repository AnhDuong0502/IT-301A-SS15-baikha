# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `shared_devices(logins, limit)` | `logins`: `list[tuple[str, str]]` (danh sách cặp `(mã tài khoản, mã thiết bị)` theo thời gian); `limit`: `int` (ngưỡng số tài khoản tối thiểu trên một thiết bị) | `dict[str, list[str]]`: ánh xạ `mã thiết bị (chuẩn hóa) -> list mã tài khoản khác nhau (chuẩn hóa)` theo thứ tự gặp lần đầu, chỉ giữ các thiết bị có `>= limit` tài khoản, thứ tự khóa theo lần đầu thiết bị xuất hiện trong nhật ký | • **Bẫy 1 (đăng nhập lại):** cùng cặp `(acc, dev)` lặp lại chỉ tính 1 lần.<br>• **Bẫy 2 (viết khác kiểu):** tự chuẩn hóa `.strip().upper()` nên `"dev-a1"`, `"DEV-A1 "` gộp chung thành `"DEV-A1"`.<br>• **Bẫy 3 (tài khoản ở nhiều thiết bị):** tài khoản vẫn được tính riêng trên từng thiết bị mà nó đăng nhập.<br>• **Bẫy 4 (`limit < 2` / rỗng):** `limit <= 1` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins = []` (với `limit >= 2`) trả `{}`.<br>• **Bẫy 5 (400.000 lượt / 50.000 thiết bị):** trả đúng `dict` trong ~0.20 giây (< 3 giây). |
| `suspicious_accounts(logins, limit)` | `logins`: `list[tuple[str, str]]`; `limit`: `int` | `list[str]`: danh sách mã tài khoản đã chuẩn hóa xuất hiện trên các thiết bị đáng ngờ, không trùng lặp, giữ đúng thứ tự gặp lần đầu trong kết quả của `shared_devices(logins, limit)` | • **Bẫy 1 & 2:** chuẩn hóa và bỏ đăng nhập trùng nhờ `shared_devices`.<br>• **Bẫy 3 (tài khoản ở nhiều thiết bị đáng ngờ):** dùng `set` khử trùng nên mỗi tài khoản chỉ xuất hiện đúng 1 lần.<br>• **Bẫy 4:** `limit < 2` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins = []` hoặc không có thiết bị vượt ngưỡng trả `[]`.<br>• **Bẫy 5:** xử lý tuyến tính trong < 3 giây. |
| `alert_lines(logins, limit)` | `logins`: `list[tuple[str, str]]`; `limit`: `int` | `list[str]`: mỗi thiết bị đáng ngờ là một chuỗi dạng `"Thiết bị <DEV>: <k> tài khoản (<KH1>, <KH2>, ...)"` theo thứ tự của `shared_devices` | • **Bẫy 1, 2, 3, 5:** kế thừa kết quả chuẩn hóa, khử trùng và tốc độ $O(n)$ từ `shared_devices`.<br>• **Bẫy 4:** `limit < 2` ném `ValueError("Ngưỡng phải từ 2 trở lên")`; `logins = []` hoặc không có thiết bị nào đủ `limit` tài khoản thì trả về `["Không có thiết bị đáng ngờ"]`. |

## 2. Chạy tay shared_devices(logins, 3)

Dữ liệu kịch bản mẫu (9 lượt):
`[("KH001", "dev-a1"), ("KH002", "DEV-B7"), ("KH003", "DEV-A1"), ("KH001", "DEV-A1"), ("KH004", "DEV-A1 "), ("KH005", "DEV-C3"), ("KH002", "DEV-C3"), ("kh006", "DEV-B7"), ("KH005", "DEV-B7")]`

| Lượt | Cặp đọc vào → Chuẩn hóa | Cặp đã gặp (`seen_pairs`) | Tài khoản theo thiết bị (`accounts_by_device`) |
|---|---|---|---|
| 1 | `("KH001", "dev-a1")` → `("KH001", "DEV-A1")` | `{("KH001","DEV-A1")}` | `{"DEV-A1": ["KH001"]}` |
| 2 | `("KH002", "DEV-B7")` → `("KH002", "DEV-B7")` | `{("KH001","DEV-A1"), ("KH002","DEV-B7")}` | `{"DEV-A1": ["KH001"], "DEV-B7": ["KH002"]}` |
| 3 | `("KH003", "DEV-A1")` → `("KH003", "DEV-A1")` | thêm `("KH003","DEV-A1")` (3 cặp) | `{"DEV-A1": ["KH001","KH003"], "DEV-B7": ["KH002"]}` |
| 4 | `("KH001", "DEV-A1")` → `("KH001", "DEV-A1")` | **Đã có trong `seen_pairs` → bỏ qua** (3 cặp) | Không đổi: `{"DEV-A1": ["KH001","KH003"], "DEV-B7": ["KH002"]}` |
| 5 | `("KH004", "DEV-A1 ")` → `("KH004", "DEV-A1")` | thêm `("KH004","DEV-A1")` (4 cặp) | `{"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002"]}` |
| 6 | `("KH005", "DEV-C3")` → `("KH005", "DEV-C3")` | thêm `("KH005","DEV-C3")` (5 cặp) | `{"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002"], "DEV-C3": ["KH005"]}` |
| 7 | `("KH002", "DEV-C3")` → `("KH002", "DEV-C3")` | thêm `("KH002","DEV-C3")` (6 cặp) | `{"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002"], "DEV-C3": ["KH005","KH002"]}` |
| 8 | `("kh006", "DEV-B7")` → `("KH006", "DEV-B7")` | thêm `("KH006","DEV-B7")` (7 cặp) | `{"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002","KH006"], "DEV-C3": ["KH005","KH002"]}` |
| 9 | `("KH005", "DEV-B7")` → `("KH005", "DEV-B7")` | thêm `("KH005","DEV-B7")` (8 cặp) | `{"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002","KH006","KH005"], "DEV-C3": ["KH005","KH002"]}` |

Bước lọc cuối cùng với `limit = 3` (`len(accs) >= 3`): loại `"DEV-C3"` (chỉ có 2 tài khoản), giữ đúng thứ tự thiết bị gặp lần đầu:
`{"DEV-A1": ["KH001", "KH003", "KH004"], "DEV-B7": ["KH002", "KH006", "KH005"]}`.

## 3. Khóa tuple và kiểm tra đăng nhập lại

- **Cấu trúc sử dụng:** Dùng tập hợp băm `seen_pairs = set()` lưu các cặp `(acc, dev)` đã chuẩn hóa. Mỗi lượt đăng nhập chỉ cần kiểm tra `(acc, dev) not in seen_pairs` và gọi `seen_pairs.add((acc, dev))` với chi phí trung bình **$O(1)$** nhờ bảng băm. Đồng thời dùng `accounts_by_device` (`dict[str, list[str]]`) để giữ nguyên cả thứ tự xuất hiện đầu tiên của thiết bị lẫn thứ tự xuất hiện đầu tiên của từng tài khoản trên thiết bị đó.
- **Vì sao khóa phải là `tuple` mà không phải `list`?**
  Trong bảng băm (`set` / khóa của `dict`), mỗi phần tử bắt buộc phải **hashable**: giá trị băm `__hash__()` không được thay đổi trong suốt vòng đời của đối tượng và phải so sánh bằng được qua `__eq__()`.
  - `tuple` gồm hai chuỗi `(acc, dev)` là kiểu **bất biến (immutable)** nên giá trị băm cố định → dùng làm phần tử của `set` hợp lệ.
  - `list` `[acc, dev]` là kiểu **khả biến (mutable)**: nếu cho phép đưa `list` vào `set` rồi sửa phần tử bên trong thì mã băm sẽ đổi, khiến phần tử nằm sai bucket và làm hỏng cấu trúc bảng băm. Vì vậy Python chặn ngay từ đầu với lỗi `TypeError: unhashable type: 'list'`.

## 4. So sánh list và set các cặp

Xét một thiết bị có $m$ tài khoản khác nhau đăng nhập (và tổng $n$ lượt đăng nhập trên toàn hệ thống):

| Tiêu chí | Cách 1: `acc in accounts_of[dev]` (tìm tuyến tính trên `list`) | Cách 2: `(acc, dev) in seen_pairs` (tra bảng băm `set`) |
|---|---|---|
| Chi phí 1 lần kiểm tra trên thiết bị đang có $m$ tài khoản | **$O(m)$** (phải quét tuần tự từng phần tử trong `list` dài tối đa $m$) | **$O(1)$ trung bình** (tính băm của tuple `(acc, dev)` rồi nhảy thẳng tới bucket) |
| Tổng chi phí thêm đủ $m$ tài khoản khác nhau vào 1 thiết bị | $0 + 1 + 2 + \dots + (m - 1) = \frac{m(m-1)}{2} = \mathbf{O(m^2)}$ | $m \times O(1) = \mathbf{O(m)}$ trung bình |
| Tổng thời gian cho $n$ lượt đăng nhập (trường hợp xấu nhất 1 thiết bị bị spam rất nhiều tài khoản) | **$O(n \cdot m)$** (có thể suy biến tới **$O(n^2)$** nếu 1 thiết bị chứa $O(n)$ tài khoản) | **$O(n)$ trung bình** (luôn tuyến tính theo số lượt đăng nhập) |
| Bộ nhớ phụ thêm cho việc kiểm tra trùng | $O(1)$ ngoài `dict` lưu danh sách | $O(u)$ để lưu `set` gồm $u$ cặp `(acc, dev)` phân biệt ($u \le n$) |

Đánh đổi bộ nhớ $O(u)$ cho `seen_pairs` giúp giữ thời gian luôn tuyến tính $O(n)$ ngay cả khi kẻ gian tạo hàng chục nghìn tài khoản trên cùng một thiết bị giả lập.

## 5. Vị trí kiểm tra limit

Kiểm tra `if limit < 2: raise ValueError("Ngưỡng phải từ 2 trở lên")` **bắt buộc phải đặt ngay ở đầu hàm `shared_devices`** vì hai lý do:
1. **Fail-fast (dừng sớm trong $O(1)$):** Nếu tham số đầu vào sai (`limit` là `1`, `0`, hoặc số âm) mà để kiểm tra ở cuối hàm, chương trình sẽ lãng phí thời gian và bộ nhớ duyệt qua toàn bộ 400.000 lượt đăng nhập, chuẩn hóa chuỗi và cấp phát `set`/`dict` vô ích trước khi báo lỗi.
2. **Đảm bảo tính đúng đắn khi nhật ký rỗng (`logins = []`):** Nếu đặt kiểm tra sau một nhánh trả sớm kiểu `if not logins: return {}` hoặc bên trong vòng lặp `for`, trường hợp gọi `shared_devices([], 1)` sẽ trả về `{}` thay vì ném `ValueError` như đặc tả ở Bẫy 4.

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|
| **1. Chuẩn mẫu:** `shared_devices(LOGINS, 3)` | `{'DEV-A1': ['KH001', 'KH003', 'KH004'], 'DEV-B7': ['KH002', 'KH006', 'KH005']}` | `{'DEV-A1': ['KH001', 'KH003', 'KH004'], 'DEV-B7': ['KH002', 'KH006', 'KH005']}` |
| **2. Bẫy 1 (đăng nhập lại):** `shared_devices([("KH1","D1"), ("KH1","D1"), ("kh1 "," d1"), ("KH2","D1")], 2)` | `{'D1': ['KH1', 'KH2']}` | `{'D1': ['KH1', 'KH2']}` |
| **3. Bẫy 2 (hoa/thường & khoảng trắng):** `shared_devices([("kh01 "," dev-x "), ("KH02","DEV-X")], 2)` | `{'DEV-X': ['KH01', 'KH02']}` | `{'DEV-X': ['KH01', 'KH02']}` |
| **4. Bẫy 3 (1 tài khoản ở 2 thiết bị đáng ngờ):** `suspicious_accounts(LOGINS, 2)` (`KH002`, `KH005` cùng nằm trên `DEV-B7` và `DEV-C3`) | `['KH001', 'KH003', 'KH004', 'KH002', 'KH006', 'KH005']` | `['KH001', 'KH003', 'KH004', 'KH002', 'KH006', 'KH005']` |
| **5. Bẫy 4a (nhật ký rỗng):** `alert_lines([], 2)`, `shared_devices([], 2)`, `suspicious_accounts([], 2)` | `['Không có thiết bị đáng ngờ']`, `{}`, `[]` | `['Không có thiết bị đáng ngờ']`, `{}`, `[]` |
| **6. Bẫy 4b (ngưỡng sai):** `shared_devices(LOGINS, 1)` (và `0`, `-3`) | `ValueError('Ngưỡng phải từ 2 trở lên')` | `ValueError('Ngưỡng phải từ 2 trở lên')` |
| **7. Bẫy 5 (dữ liệu lớn):** 400.000 lượt đăng nhập trên 50.000 thiết bị (`limit = 4`) | `len == 50000`, `result['DEV00007'] == ['KH000007', 'KH050007', 'KH100007', 'KH150007']`, `< 3s` | `len=50000`, khớp `DEV00007`, hoàn thành trong **`0.1972s`** |

## 7. Độ phức tạp

Gọi $n = \text{len}(\text{logins})$ là tổng số lượt đăng nhập, $u$ là số cặp `(tài khoản, thiết bị)` phân biệt sau chuẩn hóa ($u \le n$), và $d$ là số thiết bị phân biệt ($d \le u \le n$; độ dài mã coi như hằng số nhỏ $O(1)$):

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `shared_devices(logins, limit)` | **$O(n)$ trung bình** — duyệt $n$ lượt, mỗi lượt chuẩn hóa chuỗi ngắn $O(1)$, tra/thêm vào `seen_pairs` $O(1)$ trung bình và `append` vào `accounts_by_device` tối đa $u$ lần; cuối hàm duyệt $d \le u$ thiết bị để lọc `len(accs) >= limit`. | **$O(u)$** (tối đa **$O(n)$**) — lưu `seen_pairs` gồm $u$ tuple và `accounts_by_device` chứa tổng cộng $u$ mã tài khoản trên $d$ thiết bị. |
| `suspicious_accounts(logins, limit)` | **$O(n)$ trung bình** — gọi `shared_devices` tốn $O(n)$, sau đó duyệt tối đa $u$ phần tử trong các thiết bị đáng ngờ, mỗi phần tử kiểm tra/thêm vào `seen_accounts` tốn $O(1)$ trung bình. | **$O(u)$** (tối đa **$O(n)$**) — bộ nhớ của `shared_devices` cộng tập `seen_accounts` chứa tối đa $u$ tài khoản. |
| `alert_lines(logins, limit)` | **$O(n)$ trung bình** — gọi `shared_devices` tốn $O(n)$, sau đó ghép chuỗi `', '.join(accs)` trên các thiết bị đáng ngờ với tổng số mã tài khoản được nối không vượt quá $u \le n$. | **$O(u)$** (tối đa **$O(n)$**) — bộ nhớ của `shared_devices` và danh sách các dòng cảnh báo đầu ra. |
