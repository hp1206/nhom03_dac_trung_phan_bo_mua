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

| Khuyết tật | Cách xử lí | Lí do |
| ---------- | ---------- | ----- |

## Kết quả chính

## Môi trường

- Python
