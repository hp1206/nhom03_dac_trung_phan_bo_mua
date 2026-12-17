# Chủ đề: Đặc trưng phân bố mưa theo khung giờ và vùng miền tại Việt Nam từ dữ liệu ERA5 và GeoNames

## Câu hỏi phân tích

Trong giai đoạn 2024-8/2026, tần suất xuất hiện mưa và cường độ lượng mưa trung bình theo các khung giờ trong ngày phân hóa như thế nào giữa ba miền Bắc Bộ, Trung Bộ và Nam Bộ. Khung giờ tan tầm (16:00–19:00) có phải là khoảng thời gian ghi nhận tỷ lệ giờ mưa cao nhất hay không?

## Nguồn dữ liệu

### 1. ERA5

ERA5 là bộ dữ liệu tái phân tích khí hậu toàn cầu do Copernicus Climate Change Service cung cấp.

Thông tin nguồn dữ liệu:

- **Nhà cung cấp:** Copernicus Climate Change Service (C3S).
- **Bộ dữ liệu:** ERA5 Hourly Data on Single Levels.
- **Định dạng:** NetCDF (`.nc`).
- **Độ phân giải không gian:** 0,25°.
- **Giấy phép:** CC-BY 4.0.
- **Nguồn truy cập:** https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels

### 2. GeoNames

GeoNames là cơ sở dữ liệu địa danh địa lý toàn cầu, cung cấp thông tin về tên địa danh, tọa độ và mã hành chính. Dự án sử dụng dữ liệu địa danh Việt Nam từ tệp `VN.txt`.

Thông tin nguồn dữ liệu:

- **Nhà cung cấp:** GeoNames.
- **Định dạng ban đầu:** TSV.
- **Giấy phép:** CC-BY 4.0.
- **Nguồn truy cập:** https://download.geonames.org/export/dump/VN.zip

## Cách chạy

## Cấu trúc thư mục

```text
nhom03_dac_trung_phan_bo_mua/
|
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
├── data/
│   └── raw/
|       ├── VN.txt/
|       └──
│   ├── external/
│   ├── interim/
│   └── processed/
├── src/
│   └── dac_trung_mua/
│       ├── __init__.py
│       ├── cau_hinh.py
│       ├── lop_co_so.py
│       ├── nap.py
│       ├── lam_sach.py
│       ├── phan_tich.py
│       └── bieu_do.py
├── tests/
│   ├── du_lieu_mau/
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   └── 1_0-khao-sat-ban-dau.ipynb
├── ket_qua/
│   ├── hinh/
│   ├── bang/
│   ├── tom_tat.json
│   └── nhat_ky.log
└── tai_lieu/
    ├── BAO_CAO.pdf
    ├── SLIDE.pdf
    └── tu_dien_du_lieu.md
```

## Danh sách lớp

| Tên lớp | Tệp | Trách nhiệm |
| ------- | --- | ----------- |

## Quyết định làm sạch dữ liệu

### 1. ERA5

- **Ghi chú:** Bộ dữ liệu hiện tại qua kiểm tra sơ bộ không ghi nhận các khuyết tật nghiêm trọng kể trên. Tuy nhiên, các quy tắc này vẫn được thiết lập sẵn trong quy trình xử lý (pipeline) nhằm đảm bảo tính ổn định và kiểm soát chất lượng tự động khi mở rộng hoặc cập nhật dữ liệu mới trong tương lai.

| Khuyết tật tiềm ẩn                                                                                                 | Cách xử lý                                                                                                      | Lý do chọn cách đó                                                                                                                                                                        |
| :----------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Dữ liệu chưa được kiểm chứng** (`expver = "005"`)                                                                | Xóa các dòng có `expver = "005"`.                                                                               | Mã `"005"` là dữ liệu chưa được kiểm tra/hiệu chỉnh chính xác (thường là dữ liệu sơ bộ/dự báo nhanh), giữ lại có thể làm sai lệch độ tin cậy của phân tích.                               |
| **Dữ liệu bị thiếu (Missing values)** tại các cột `longitude`, `latitude` hoặc `tp`                                | Xóa các dòng có giá trị `NaN` ở ít nhất một trong ba cột trên.                                                  | Tọa độ địa lý và lượng mưa là các thông tin cốt lõi. Không có tọa độ hoặc giá trị `tp` thì dòng dữ liệu không có ý nghĩa phân tích không gian/thời gian, việc nội suy cũng dễ gây sai số. |
| **Không đồng nhất múi giờ** (`valid_time` ở UTC)                                                                   | Chuyển đổi múi giờ của cột `valid_time` từ UTC sang **UTC+7**.                                                  | Đồng bộ hóa thời gian với múi giờ địa phương (Việt Nam), giúp việc đối chiếu, trực quan hóa và phân tích theo ngày/giờ thực tế trở nên chính xác và dễ hiểu hơn.                          |
| **Nhiễu âm thuật toán & đơn vị chưa thuận tiện** (`tp` có giá trị âm rất nhỏ do sai số mô hình; đơn vị là mét `m`) | Khử âm nhiễu vào những ngày trời quang (gán giá trị âm nhiễu về 0) và nhân 1000 để đổi đơn vị từ `m` sang `mm`. | Lượng mưa thực tế không âm (nhiễu do sai số thuật toán); đơn vị `mm` là chuẩn khí tượng giúp dễ đọc và so sánh hơn `m`.                                                                   |
| **Giá trị ngoại lai / bất thường (Outliers)** (`tp` nhỏ hơn 0 mm hoặc lớn hơn 500 mm)                              | Loại bỏ các dòng có `tp` nhỏ hơn 0 mm hoặc lớn hơn 500 mm.                                                      | Loại bỏ các giá trị vô lý (âm) hoặc cực đoan bất thường (> 500 mm) để tránh làm lệch kết quả thống kê và mô hình dự báo.                                                                  |

### 2. GeoNames

- **Ghi chú:** Bộ dữ liệu hiện tại qua kiểm tra sơ bộ có thể tồn tại một số khuyết tật về tính đầy đủ, tính nhất quán và mức độ phù hợp của thông tin địa danh. Các quy tắc làm sạch được thiết lập trong quy trình xử lý (pipeline) nhằm chuẩn hóa dữ liệu, đảm bảo chất lượng thông tin địa lý và duy trì tính ổn định khi cập nhật dữ liệu mới trong tương lai.

| Khuyết tật tiềm ẩn                                                                                                           | Cách xử lý                                                                                                                                                                      | Lý do chọn cách đó                                                                                                                                      |
| ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Dữ liệu chứa các cột không cần thiết** cho quá trình phân tích.                                                            | Chỉ giữ lại các cột cần thiết theo cấu hình.                                                                                                                                    | Giảm dung lượng dữ liệu, đơn giản hóa quá trình xử lý và tránh sử dụng thông tin không liên quan.                                                       |
| **Dữ liệu bị thiếu (Missing value)** tại các cột cần sử dụng như `admin1_code`, `latitude`, `longitude`, `feature_class`,... | Loại bỏ những bản ghi có giá trị khuyết như `NaN` hoặc `chuỗi rỗng` nếu xuất hiện trong các cột trên.                                                                           | Đảm bảo dữ liệu có đầy đủ thông tin cần thiết cho quá trình xác định địa danh, vị trí địa lý và phân vùng hành chính.                                   |
| **Sai kiểu dữ liệu** cho các cột `latitude`, `longitude` và `population`.                                                    | Chuyển đổi các cột về kiểu dữ liệu số; các giá trị không thể chuyển đổi được sẽ bị chuyển thành `NaN`, sau đó loại bỏ những bản ghi có giá trị `NaN` xuất hiện tại ba cột trên. | Đảm bảo dữ liệu có kiểu dữ liệu phù hợp cho các phép tính toán, xử lý không gian và thống kê dân số; tránh lỗi trong các bước xử lý tiếp theo.          |
| **Dữ liệu chứa mã tỉnh (`admin1_code`) bất thường** hoặc **đơn vị hành chính không còn tồn tại.**                            | Loại bỏ các bản ghi có `feature_code` kết thúc bằng ký tự `H` (địa danh lịch sử) và bản ghi có `admin1_code`(mã tỉnh) bất thường.                                               | Loại bỏ các địa danh lịch sử và những bản ghi không xác định được đơn vị hành chính hiện hành, đảm bảo tính nhất quán của dữ liệu khi phân vùng địa lý. |
| **Dữ liệu chứa các loại địa danh không phục vụ mục tiêu nghiên cứu.**                                                        | Chỉ giữ các bản ghi có `feature_class` thuộc nhóm `A` và `P` (địa điểm có nhiều cư dân sinh sống).                                                                              | Tập trung vào đơn vị hành chính và địa điểm có người cư trú, phù hợp với mục tiêu phân tích theo vùng miền.                                             |
| **Dữ liệu chứa địa danh không thuộc Việt Nam.**                                                                              | Sử dụng `country_code` để chỉ giữ lại các bản ghi có mã quốc gia VN.                                                                                                            | Giới hạn phạm vi nghiên cứu trong lãnh thổ Việt Nam.                                                                                                    |

## Kết quả chính

## Môi trường

- Python
