# Chủ đề: Đặc trưng phân bố mưa theo khung giờ và vùng miền tại Việt Nam từ dữ liệu ERA5 và GeoNames

## Giới thiệu:

Dự án nghiên cứu đặc trưng phân bố lượng mưa theo khung giờ và vùng miền tại Việt Nam trong giai đoạn từ tháng 01/2024 đến tháng 08/2026.

Dự án sử dụng dữ liệu khí tượng ERA5 của Copernicus Climate Change Service (C3S) kết hợp với dữ liệu địa danh GeoNames để tổ chức, xử lý và phân tích lượng mưa theo không gian và thời gian.

## Nguồn dữ liệu:

### 1. ERA5

ERA5 là bộ dữ liệu tái phân tích khí hậu toàn cầu do Copernicus Climate Change Service cung cấp.

Thông tin nguồn dữ liệu:

- Nhà cung cấp: Copernicus Climate Change Service (C3S).

- Bộ dữ liệu: ERA5 Hourly Data on Single Levels.

- Định dạng: NetCDF (.nc).

- Độ phân giải không gian: 0,25°.

- Giấy phép: CC-BY 4.0.

Nguồn truy cập: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels

### 2. GeoNames:

GeoNames là cơ sở dữ liệu địa danh địa lý toàn cầu, cung cấp thông tin về tên địa danh, tọa độ và mã hành chính.

Dự án sử dụng dữ liệu địa danh Việt Nam từ tệp VN.txt.

Thông tin nguồn dữ liệu:

- Nhà cung cấp: GeoNames.

- Định dạng ban đầu: TSV.

- Giấy phép: CC-BY 4.0.

Nguồn truy cập: https://download.geonames.org/export/dump/VN.zip

## Mô tả dữ liệu:

### 1. ERA5

| Tên biến   | Ý nghĩa                                                                                                                                        | Kiểu dữ liệu | Đơn vị  | Miền giá trị                                     |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | ------------ | ------- | ------------------------------------------------ |
| valid_time | Thời điểm ghi nhận dữ liệu                                                                                                                     | Datetime     | UTC     | 2024-01-01 00:00:00 đến <br> 2026-12-08 08:00:00 |
| latitude   | Vĩ độ                                                                                                                                          | float64      | Độ      | 8.5 - 23.5                                       |
| longitude  | Kinh độ                                                                                                                                        | float64      | Độ      | 102.0 - 110.0                                    |
| tp         | Tổng lượng mua tích lũy theo giờ                                                                                                               | float34      | mét (m) | 0.0 - 0,059767                                   |
| number     | Chỉ số thành viên tổ hợp (ensemble member)                                                                                                     | int64        | Không   | 0 (Giá trị không đổi)                            |
| expver     | Experiment Version (Phiên bản dữ liệu). "0001" là dữ liệu ERA5 chính thức đã kiểm định; "0005" là dữ liệu cập nhật gần thời gian thực (ERA5T). | str          | Không   | "0001" và "0005"                                 |

### 2. GeoNames

| Tên cột           | Ý nghĩa                                | Kiểu dữ liệu | Đơn vị                | Miền giá trị                         |
| ----------------- | -------------------------------------- | ------------ | --------------------- | ------------------------------------ |
| geonameid         | Mã định danh duy nhất của địa danh     | int          | Không                 | Không                                |
| name              | Tên địa danh                           | str          | Không                 | Không                                |
| asciiname         | Tên địa danh dạng ASCII                | str          | Không                 | Không                                |
| alternatenames    | Các tên gọi thay thế                   | str          | Không                 | Không                                |
| latitude          | Vĩ độ                                  | float64      | Độ                    | -90 đến 90 Độ                        |
| longitude         | Kinh độ                                | float64      | Độ                    | 180 đến 180 Độ                       |
| feature_class     | Nhóm đối tượng địa lý                  | str          | Không                 | A, H, L, P, R, S, T, U, V            |
| feature_code      | Mã phân loại chi tiết đối tượng địa lý | str          | Không                 | Các mã phân loại GeoNames            |
| country_code      | Mã quốc gia                            | str          | Mã ISO 3166-1 alpha-2 | Không                                |
| admin1_code       | Mã đơn vị hành chính cấp 1             | str          | Không                 | Theo hệ thống mã hành chính GeoNames |
| admin2_code       | Mã đơn vị hành chính cấp 2             | str          | Không                 | Theo hệ thống mã hành chính GeoNames |
| population        | Dân số của địa danh                    | int          | Không                 | Số nguyên không âm Người             |
| elevation         | Độ cao của địa danh                    | int          | Không                 | Giá trị độ cao nếu có m              |
| dem               | Độ cao địa hình theo mô hình số độ cao | int          | Không                 | Giá trị độ cao nếu có m              |
| timezone          | Múi giờ của địa danh                   | str          | Không                 | Tên múi giờ IANA                     |
| modification_date | Ngày cập nhật bản ghi                  | date         | Không                 | Dạng YYYY-MM-DD                      |

## Công nghệ sử dụng:

- Python.
- Pandas.
- Numpy.
- Xarray.
- Matplotlib.
- Pytest.
