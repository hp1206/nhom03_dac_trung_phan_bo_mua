# Chủ đề: Đặc trưng phân bố mưa theo khung giờ và vùng miền tại Việt Nam từ dữ liệu ERA5 và GeoNames

## Giới thiệu

Dự án nghiên cứu đặc trưng phân bố lượng mưa theo khung giờ và vùng miền tại Việt Nam trong giai đoạn từ tháng 01/2024 đến tháng 08/2026.

Dự án sử dụng dữ liệu khí tượng ERA5 của Copernicus Climate Change Service (C3S) kết hợp với dữ liệu địa danh GeoNames để tổ chức, xử lý và phân tích lượng mưa theo không gian và thời gian.

## Nguồn dữ liệu

### 1. ERA5

ERA5 là bộ dữ liệu tái phân tích khí hậu toàn cầu do Copernicus Climate Change Service cung cấp.

Thông tin nguồn dữ liệu:

* **Nhà cung cấp:** Copernicus Climate Change Service (C3S).
* **Bộ dữ liệu:** ERA5 Hourly Data on Single Levels.
* **Định dạng:** NetCDF (`.nc`).
* **Độ phân giải không gian:** 0,25°.
* **Giấy phép:** CC-BY 4.0.
* **Nguồn truy cập:** https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels

### 2. GeoNames

GeoNames là cơ sở dữ liệu địa danh địa lý toàn cầu, cung cấp thông tin về tên địa danh, tọa độ và mã hành chính. Dự án sử dụng dữ liệu địa danh Việt Nam từ tệp `VN.txt`.

Thông tin nguồn dữ liệu:

* **Nhà cung cấp:** GeoNames.
* **Định dạng ban đầu:** TSV.
* **Giấy phép:** CC-BY 4.0.
* **Nguồn truy cập:** https://download.geonames.org/export/dump/VN.zip

## Mô tả dữ liệu

### 1. ERA5

#### Bảng thông số kỹ thuật

| Tên biến | Kiểu dữ liệu | Miền giá trị (Min – Max) | Đơn vị |
| :--- | :--- | :--- | :--- |
| `valid_time` | `datetime64[ns]` | 2024-01-01 00:00:00 đến 2026-08-12 08:00:00 | Giờ (UTC) |
| `latitude` | `float64` | 8,5 đến 23,5 | Độ Bắc (°N) |
| `longitude` | `float64` | 102,0 đến 110,0 | Độ Đông (°E) |
| `tp` | `float32` | 0,0 đến 0,059767 | Mét (m) |
| `number` | `int64` | 0 (Giá trị không đổi) | Không có (Chỉ số) |
| `expver` | `str` | `"0001"` và `"0005"` | Không có (Mã phiên bản) |

#### Ý nghĩa chuyên môn & Đặc điểm từng biến

* **`valid_time`**: Thời điểm hiệu lực của dữ liệu theo múi giờ chuẩn quốc tế (UTC). Dữ liệu được ghi nhận liên tục từng giờ.
* **`latitude`**: Vĩ độ Bắc. Trải dài từ vùng mũi Cà Mau (8,5°N) đến cực Bắc Hà Giang (23,5°N), bước nhảy lưới là 0,25°.
* **`longitude`**: Kinh độ Đông. Trải dài từ cực Tây Điện Biên (102,0°E) ra đến vùng biển Hoàng Sa/miền Trung (110,0°E), bước nhảy lưới là 0,25°.
* **`tp`**: *Total Precipitation* (Tổng lượng mưa tích lũy theo giờ). Đơn vị gốc của ERA5 là mét (m), tương đương 0 mm đến khoảng 59,77 mm/giờ. Bao gồm cả mưa đối lưu và mưa diện rộng.
* **`number`**: Chỉ số thành viên tổ hợp (*ensemble member*). Giá trị bằng 0 thể hiện đây là dữ liệu tái phân tích độ phân giải cao đơn lẻ (HRES).
* **`expver`**: *Experiment Version* (Phiên bản dữ liệu). `"0001"` là dữ liệu ERA5 chính thức đã kiểm định; `"0005"` là dữ liệu cập nhật gần thời gian thực (ERA5T).

### 2. GeoNames

| Tên cột | Ý nghĩa | Kiểu dữ liệu | Đơn vị | Miền giá trị |
| :--- | :--- | :--- | :--- | :--- |
| `geonameid` | Mã định danh duy nhất của địa danh | `int` | Không | Số nguyên dương |
| `name` | Tên địa danh | `str` | Không | Chuỗi ký tự UTF-8 |
| `asciiname` | Tên địa danh dạng ASCII | `str` | Không | Chuỗi ký tự ASCII |
| `alternatenames` | Các tên gọi thay thế | `str` | Không | Danh sách phân tách bằng dấu phẩy |
| `latitude` | Vĩ độ | `float64` | Độ | \-90 đến 90 |
| `longitude` | Kinh độ | `float64` | Độ | \-180 đến 180 |
| `feature_class` | Nhóm đối tượng địa lý | `str` | Không | A, H, L, P, R, S, T, U, V |
| `feature_code` | Mã phân loại chi tiết đối tượng địa lý | `str` | Không | Các mã phân loại GeoNames |
| `country_code` | Mã quốc gia | `str` | Không | Mã ISO 3166-1 alpha-2 (VD: `"VN"`) |
| `admin1_code` | Mã đơn vị hành chính cấp 1 | `str` | Không | Theo hệ thống mã hành chính GeoNames |
| `admin2_code` | Mã đơn vị hành chính cấp 2 | `str` | Không | Theo hệ thống mã hành chính GeoNames |
| `population` | Dân số của địa danh | `int` | Người | Số nguyên không âm |
| `elevation` | Độ cao của địa danh | `int` | Mét (m) | Giá trị độ cao (nếu có) |
| `dem` | Độ cao địa hình theo mô hình số độ cao | `int` | Mét (m) | Giá trị độ cao (nếu có) |
| `timezone` | Múi giờ của địa danh | `str` | Không | Tên múi giờ IANA (VD: `"Asia/Ho_Chi_Minh"`) |
| `modification_date` | Ngày cập nhật bản ghi | `date` | Không | Dạng `YYYY-MM-DD` |

## Công nghệ sử dụng

* Python
* Pandas
* NumPy
* Xarray
* Matplotlib
* Pytest