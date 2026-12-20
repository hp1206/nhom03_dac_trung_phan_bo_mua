# 1. Bộ dữ liệu ERA5 (Dữ liệu tái phân tích khí tượng)

## 1.1. Bảng đặc tả kỹ thuật

| Tên biến | Kiểu dữ liệu | Miền giá trị (Min – Max) | Đơn vị | Mô tả ngắn |
| :--- | :--- | :--- | :--- | :--- |
| `valid_time` | `datetime64[ns]` | `2024-01-01 00:00:00` – `2026-12-12 03:00:00` | Giờ (UTC) | Thời điểm hiệu lực của dữ liệu |
| `latitude` | `float64` | 8,5 – 23,5 | Độ (`°`) | Vĩ độ |
| `longitude` | `float64` | 102,0 – 110,0 | Độ (`°`) | Kinh độ |
| `tp` | `float32` | 0,0 – 0,059767 | Mét (`m`) | Tổng lượng mưa tích lũy theo giờ |
| `number` | `int64` | 0 (hằng số) | Không | Chỉ số thành viên tổ hợp |
| `expver` | `str` | `"0001"`, `"0005"` | Không | Mã phiên bản thử nghiệm |

## 1.2. Ý nghĩa chuyên môn và đặc điểm biến

* **`valid_time`**: Thời điểm hiệu lực của dữ liệu theo giờ phối hợp quốc tế (UTC), được ghi nhận liên tục với bước thời gian 1 giờ.
* **`latitude`**: Vĩ độ Bắc, trải dài từ vùng mũi Cà Mau ($8,5^\circ\text{N}$) đến cực Bắc Hà Giang ($23,5^\circ\text{N}$), với độ phân giải lưới $0,25^\circ$.
* **`longitude`**: Kinh độ Đông, trải dài từ cực Tây Điện Biên ($102,0^\circ\text{E}$) đến vùng biển miền Trung/Hoàng Sa ($110,0^\circ\text{E}$), với độ phân giải lưới $0,25^\circ$.
* **`tp`** (*Total Precipitation*): Tổng lượng mưa tích lũy theo giờ (bao gồm mưa đối lưu và mưa diện rộng). Đơn vị gốc là mét (`m`), tương đương khoảng $0,0\text{ – }59,77\text{ mm/giờ}$.
* **`number`**: Chỉ số thành viên tổ hợp (*ensemble member*). Giá trị cố định bằng `0` biểu thị dữ liệu tái phân tích độ phân giải cao đơn lẻ (*HRES*).
* **`expver`** (*Experiment Version*): Mã phiên bản dữ liệu. Giá trị `"0001"` là dữ liệu ERA5 chính thức đã qua kiểm định; `"0005"` là dữ liệu cập nhật gần thời gian thực (*ERA5T*).

---

# 2. Bộ dữ liệu GeoNames (Dữ liệu địa danh)

## 2.1. Bảng đặc tả kỹ thuật

| Tên biến | Kiểu dữ liệu | Miền giá trị | Đơn vị | Mô tả ngắn |
| :--- | :--- | :--- | :--- | :--- |
| `geonameid` | `int64` | Số nguyên dương | Không | Mã định danh duy nhất của địa danh |
| `name` | `str` | Chuỗi ký tự UTF-8 | Không | Tên địa danh (bản địa/chuẩn) |
| `asciiname` | `str` | Chuỗi ký tự ASCII | Không | Tên địa danh không dấu (dạng ASCII) |
| `alternatenames` | `str` | Danh sách phân tách bằng dấu `,` | Không | Các tên gọi thay thế khác |
| `latitude` | `float64` | \-90,0 – 90,0 | Độ (`°`) | Vĩ độ |
| `longitude` | `float64` | \-180,0 – 180,0 | Độ (`°`) | Kinh độ |
| `feature_class` | `str` | `A`, `H`, `L`, `P`, `R`, `S`, `T`, `U`, `V` | Không | Nhóm đối tượng địa lý |
| `feature_code` | `str` | Theo bảng mã GeoNames | Không | Mã phân loại chi tiết đối tượng địa lý |
| `country_code` | `str` | Mã ISO 3166-1 alpha-2 (VD: `"VN"`) | Không | Mã quốc gia |
| `admin1_code` | `str` | Theo hệ thống mã GeoNames | Không | Mã đơn vị hành chính cấp 1 |
| `admin2_code` | `str` | Theo hệ thống mã GeoNames | Không | Mã đơn vị hành chính cấp 2 |
| `population` | `int64` | Số nguyên không âm ($\ge 0$) | Người | Dân số của địa danh |
| `elevation` | `int64` | Số nguyên (nếu có) | Mét (`m`) | Độ cao địa danh (so với mực nước biển) |
| `dem` | `int64` | Số nguyên (nếu có) | Mét (`m`) | Độ cao địa hình theo mô hình số độ cao (*DEM*) |
| `timezone` | `str` | Chuẩn IANA (VD: `"Asia/Ho_Chi_Minh"`) | Không | Múi giờ của địa danh |
| `modification_date` | `date` | Định dạng `YYYY-MM-DD` | Không | Ngày cập nhật bản ghi gần nhất |