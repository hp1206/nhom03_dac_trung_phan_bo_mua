# Đặc trưng phân bố mưa theo khung giờ và vùng miền tại Việt Nam từ dữ liệu ERA5 và GeoNames

## Cau hoi phan tich

Trong giai đoạn **1/2024–9/2026**, tần suất xuất hiện mưa và cường độ lượng mưa trung bình theo các khung giờ trong ngày phân hóa như thế nào giữa ba miền **Bắc Bộ**, **Trung Bộ** và **Nam Bộ**? Khung giờ tan tầm (**16:00–19:00**) có phải là khoảng thời gian ghi nhận tỷ lệ giờ mưa cao nhất hay không?

## Nguon du lieu

### 1. ERA5 Hourly Data on Single Levels (`data/raw/era5_vn_tp_<nam>.nc`)

Bộ dữ liệu tái phân tích khí hậu theo giờ trên lưới đều `0,25° × 0,25°` của Copernicus Climate Change Service (C3S), trích xuất biến tổng lượng mưa theo giờ (`tp`) cho khung tọa độ Việt Nam (`8,5°N–23,5°N`, `102,0°E–110,0°E`).

- **Nhà cung cấp:** Copernicus Climate Change Service (C3S).
- **Định dạng:** NetCDF4 (`.nc`), 3 tệp (`2024`, `2025`, `2026`), tổng **51.991.764 dòng thô**, 6 cột gốc (chọn 5 cột sử dụng).
- **Giấy phép:** CC-BY 4.0 / Copernicus C3S License.
- **Nguồn truy cập:** https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels

### 2. GeoNames Vietnam (`data/raw/VN.txt`)

Cơ sở dữ liệu địa danh địa lý Việt Nam cung cấp tọa độ, phân loại địa danh (`feature_class`, `feature_code`), mã hành chính cấp tỉnh (`admin1_code`) và dân số (`population`), dùng để gán nhãn hành chính cho các ô lưới `0,25°` trên đất liền.

- **Nhà cung cấp:** GeoNames.
- **Định dạng:** TSV không tiêu đề, **67.170 dòng thô**, 19 cột gốc (chọn 9 cột sử dụng).
- **Giấy phép:** CC-BY 4.0.
- **Nguồn truy cập:** https://download.geonames.org/export/dump/VN.zip

### 3. Bảng tra cứu tỉnh – vùng kinh tế–xã hội – miền (`data/external/tinh_mien.csv`)

Bảng đối chiếu **34 tỉnh/thành phố** Việt Nam (sau sáp nhập đơn vị hành chính) sang **6 vùng kinh tế–xã hội** và **3 miền** (`Bac`, `Trung`, `Nam`).

- **Nguồn:** Nhóm 03 biên soạn từ danh mục hành chính Việt Nam (theo **Wikipedia**).
- **Định dạng:** CSV (UTF-8-SIG), 34 dòng, 5 cột (`ten_tinh`, `ten_chuan`, `vung_kt_xh`, `mien`, `mien_day_du`).

## Cach chay

### 1. Chuẩn bị dữ liệu thô

- Tải 3 tệp ERA5 (`era5_vn_tp_2024.nc`, `era5_vn_tp_2025.nc`, `era5_vn_tp_2026.nc`) từ C3S và giải nén `VN.txt` từ `VN.zip` của GeoNames, đặt vào `data/raw/`.
- Đảm bảo tệp tra cứu `tinh_mien.csv` nằm trong `data/external/`.
- **Lưu ý về tải tự động qua `cdsapi`:** Cơ chế tải API trong `BoTaiERA5` chỉ áp dụng với người dùng đã có tài khoản Copernicus CDS, đã chấp nhận giấy phép bộ dữ liệu và cấu hình tệp cá nhân `~/.cdsapirc` (đồng thời cài gói `cdsapi`). Trong trường hợp hàng đợi máy chủ ECMWF cao tải, quá trình tải có thể mất khoảng **20 phút** (trường hợp xấu nhất). Do đó, trong phạm vi đồ án, khuyến khích sử dụng trực tiếp bộ dữ liệu đệm đã có sẵn trong `data/raw/` để chạy lại nhanh và ổn định offline.

### 2. Cài đặt môi trường ảo và chạy toàn bộ pipeline

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Chay toan bo 4 giai doan (nap -> lam-sach -> phan-tich -> bieu-do)
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoac chay tung giai doan doc lap
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do

# Chay bo kiem thu tu dong (khong can mang, khong can data/)
pytest -q
```

## Cau truc thu muc

```text
nhom03_dac_trung_phan_bo_mua/
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── .gitignore
├── data/
│   ├── raw/
│   │   ├── era5_vn_tp_2024.nc
│   │   ├── era5_vn_tp_2025.nc
│   │   ├── era5_vn_tp_2026.nc
│   │   └── VN.txt
│   ├── external/
│   │   └── tinh_mien.csv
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
│   │   ├── era5_mau.nc
│   │   ├── geonames_mau.txt
│   │   └── tinh_mien_mau.csv
│   ├── test_nap.py
│   ├── test_lam_sach.py
│   ├── test_phan_tich.py
│   └── test_bieu_do.py
├── notebooks/
│   └── 1.0-khao-sat-ban-dau.ipynb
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

## Danh sach lop

| Tên lớp | Tệp | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuAn`, `LoiCauHinh`, `LoiThieuCot`, `LoiDuLieu` | `src/dac_trung_mua/lop_co_so.py` | Hệ thống ngoại lệ riêng của dự án, kế thừa từ `Exception`, phân biệt rõ lỗi cấu hình, thiếu cột và lỗi dữ liệu. |
| `BoNapDuLieu` *(ABC)* | `src/dac_trung_mua/lop_co_so.py` | Lớp trừu tượng định nghĩa giao diện chuẩn `nap()` và `nap_nhieu()` cùng các hàm kiểm tra tệp/cột dùng chung. |
| `BoLamSach` *(ABC)* | `src/dac_trung_mua/lop_co_so.py` | Lớp trừu tượng định nghĩa giao diện `thuc_hien()` và kiểm tra 3 ca biên đầu vào cho các bộ làm sạch. |
| `CauHinh` *(cùng các dataclass con `DuAn`, `DuongDan`, `CauHinhNap`, `CauHinhLamSach`, `CauHinhPhanTich`, `CauHinhBieuDo`, …)* | `src/dac_trung_mua/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ và đóng gói bất biến toàn bộ tham số từ `cau_hinh.yaml`. |
| `BoNapERA5` | `src/dac_trung_mua/nap.py` | Kế thừa `BoNapDuLieu`, đọc tệp NetCDF4 (`.nc`) bằng `xarray`/`h5netcdf` và xuất bảng ERA5 thô. |
| `BoNapGeoNames` | `src/dac_trung_mua/nap.py` | Kế thừa `BoNapDuLieu`, đọc tệp TSV 19 cột không tiêu đề (`VN.txt`), giữ nguyên chuỗi `"00"` và ô trống. |
| `BoNapTinhMien` | `src/dac_trung_mua/nap.py` | Kế thừa `BoNapDuLieu`, đọc tệp CSV UTF-8-SIG ánh xạ 34 tỉnh/TP sang vùng KT–XH và miền. |
| `BoTaiERA5` | `src/dac_trung_mua/nap.py` | Kiểm tra bộ đệm `data/raw/*.nc` và chỉ tải dữ liệu ERA5 qua CDS API khi thiếu tệp. |
| `BoLamSachERA5` | `src/dac_trung_mua/lam_sach.py` | Kế thừa `BoLamSach`, lọc bản chính thức bằng `expver`, đổi UTC→UTC+7, quy đổi `m → mm`, khử nhiễu âm nhỏ, lọc ngưỡng vật lý và khử trùng khóa. |
| `BoLamSachGeoNames` | `src/dac_trung_mua/lam_sach.py` | Kế thừa `BoLamSach`, lọc khuyết tật thiếu/sai kiểu/mã `"00"`/lịch sử, chuẩn hóa 34 tên tỉnh `ADM1` và khử trùng theo lưới `0,25°`. |
| `BaoCaoLamSach` | `src/dac_trung_mua/lam_sach.py` | Chứa đối tượng `BoLamSach`, tính lười (`@cached_property`) và truy xuất 4 chỉ số khuyết tật qua `__getitem__` và `thanh_dict()`. |
| `BoHopNhat` | `src/dac_trung_mua/phan_tich.py` | Hợp nhất ERA5 sạch × GeoNames sạch × `tinh_mien.csv`, ghi nhận rõ số dòng ngoài đất liền bị loại và lọc giai đoạn phân tích. |
| `BoPhanTich` | `src/dac_trung_mua/phan_tich.py` | Sinh cột dẫn xuất (`gio`, `thang`, `khung_gio`, `co_mua`), tổng hợp thống kê mô tả theo nhóm và tính các chỉ số trả lời câu hỏi. |
| `BoVeBieuDo` | `src/dac_trung_mua/bieu_do.py` | Chứa `BoPhanTich`, xuất bộ 5 biểu đồ chính thức định dạng PNG (≥ 150 dpi) phục vụ báo cáo và trình chiếu. |

## Quyet dinh lam sach du lieu

### 1. Nguồn ERA5 (51.991.764 → 48.519.339 dòng chính thức)

| Khuyết tật gặp phải / kiểm soát | Cách xử lý | Lý do chọn cách đó (và hệ quả của cách khác) |
| :--- | :--- | :--- |
| **Bản dữ liệu tạm thời chưa kiểm định** (`expver = "0005"`, **3.472.425 dòng**) | Chỉ giữ các dòng có `expver` thuộc bản chính thức (`"0001"`/`"1"`), loại bỏ ERA5T (`"0005"`). | Đảm bảo toàn bộ chuỗi số liệu đồng nhất về chất lượng tái phân tích. Nếu giữ lại `"0005"`, số liệu các tháng cuối năm 2026 sẽ lẫn bản sơ bộ dễ sai lệch khi đối chiếu liên năm. |
| **Sai kiểu dữ liệu & giá trị thiếu** ở khóa `(valid_time, latitude, longitude)` hoặc `tp` | Ép kiểu `valid_time` sang `datetime`, tọa độ và `tp` sang số (`errors="coerce"`), sau đó xóa các dòng `NaN`/`NaT`. | Tọa độ, thời gian và lượng mưa là thông tin cốt lõi; nếu nội suy hoặc điền trung bình vào `tp` sẽ tạo ra các giờ mưa giả và làm sai lệch tỷ lệ giờ mưa (`co_mua`). |
| **Lệch múi giờ** (`valid_time` ở UTC) | Cộng bù `+7 giờ` sang giờ Việt Nam (`UTC+7`). | Khung giờ tan tầm `16:00–19:00` phải tính theo giờ địa phương; giữ nguyên UTC sẽ làm lệch pha chu kỳ mưa đối lưu tới 7 giờ. |
| **Đơn vị mét & nhiễu âm số học** (`tp` đơn vị `m`; sai số làm tròn âm rất nhỏ) | Nhân `1000` để đổi `m → mm` trước, sau đó gán các giá trị trong khoảng `[-0,001; 0) mm` về `0,0 mm`. | Đơn vị `mm/giờ` là chuẩn khí tượng; khử nhiễu sau khi quy đổi đảm bảo khớp ngưỡng cấu hình `nguong_am_nho = -0,001 mm`. Nếu xóa thay vì gán `0`, sẽ làm mất các giờ trời quang và đẩy tần suất mưa lên cao giả tạo. |
| **Giá trị ngoài miền vật lý** (`tp < 0 mm` sau khử nhiễu hoặc `tp > 500 mm/giờ`) | Đánh dấu thành `NaN` và loại bỏ. | Giá trị âm lớn hoặc vượt 500 mm/giờ là bất thường vật lý; nếu giữ lại hoặc cắt cụt (`clip`) về 500 mm sẽ làm méo trung bình cường độ mưa. |
| **Bản ghi trùng khóa** `(valid_time, latitude, longitude)` | Giữ bản ghi đầu tiên (`drop_duplicates(keep="first")`). | Mỗi ô lưới tại một thời điểm chỉ có một giá trị mưa duy nhất; nếu giữ trùng sẽ nhân đôi trọng số của các ô/giờ bị lặp. |

### 2. Nguồn GeoNames (67.170 → 586 ô lưới `0,25°`; tổng khuyết tật xử lý: 320 thiếu, 52.735 trùng, 1.141 danh mục chuẩn hóa)

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó (và hệ quả của cách khác) |
| :--- | :--- | :--- |
| **Giá trị thiếu & thiếu ẩn** (`16` ô rỗng + `304` mã `admin1_code = "00"`, tổng **320 dòng**) | Xóa các bản ghi rỗng ở cột sử dụng và mã tỉnh không xác định `"00"`. | Mã `"00"` là mã khuyết ẩn của GeoNames, không thể ánh xạ về tỉnh nào; nếu giữ lại sẽ sinh nhóm "không xác định" làm nhiễu phép so sánh 3 miền. |
| **Sai kiểu dữ liệu** ở `latitude`, `longitude`, `population` | Ép sang kiểu số (`errors="coerce"`) và loại bỏ dòng lỗi. | Ngăn lỗi tính toán khi làm tròn về lưới `0,25°` và khi sắp xếp dân số; thay bằng 0 sẽ gán sai tọa độ về điểm `(0°, 0°)`. |
| **Địa danh ngoài phạm vi & mã lịch sử** (`13.443` ngoài `VN`/lớp `A, P`; `77` mã kết thúc bằng `H`; `9` mã không thuộc 34 `ADM1`) | Chỉ giữ `country_code == "VN"`, `feature_class ∈ {A, P}`, loại `feature_code` kết thúc bằng `"H"` và giữ đúng 34 mã `ADM1` hiện hành. | Đảm bảo chỉ dùng đơn vị hành chính và điểm dân cư Việt Nam còn hiệu lực; nếu giữ địa danh lịch sử hoặc sông/núi không có mã tỉnh chuẩn sẽ làm lệch ranh giới ô lưới. |
| **Danh mục tên tỉnh chưa chuẩn hóa** (`32/34` tên `ADM1` lệch chuẩn, tổng **1.141** bản ghi chuẩn hóa) | Chuyển chữ thường, bỏ tiền tố (`tinh`, `thanh pho`), hậu tố (`city`, `province`) và áp bảng tra (`hanoi → ha noi`, `thua thien hue → hue`). | Khớp tuyệt đối 34/34 tỉnh với `tinh_mien.csv`; nếu khớp chuỗi thô sẽ làm rớt gần như toàn bộ dữ liệu tỉnh khi hợp nhất. |
| **Trùng nhiều địa danh trên cùng ô lưới `0,25°`** (**52.735 bản ghi trùng**, gồm 218 ô biên giới có ≥ 2 tỉnh) | Làm tròn tọa độ về bội số `0,25°`, chọn duy nhất 1 tỉnh đại diện theo thứ tự ưu tiên: `so_diem` giảm → `tong_population` giảm → `admin1_code` tăng. | Tạo ánh xạ 1–1 chắc chắn giữa ô lưới ERA5 và tỉnh, có tính tái lập tuyệt đối. Nếu chọn ngẫu nhiên hoặc giữ nhiều tỉnh trên 1 ô sẽ gây nhân bản dòng mưa ERA5 khi `merge`. |

### 3. Hợp nhất 3 nguồn dữ liệu (48.519.339 → 13.995.709 dòng phân tích)

| Tình huống khi hợp nhất | Cách xử lý | Lý do chọn cách đó (và hệ quả của cách khác) |
| :--- | :--- | :--- |
| **Khóa tọa độ không khớp** (**34.515.496 dòng** thuộc vùng biển/lãnh thổ lân cận ngoài 581 ô đất liền) | Dùng `inner join` giữa ERA5 sạch và GeoNames sạch, đồng thời ghi rõ số dòng khớp/không khớp vào `ket_qua/nhat_ky.log`. | Câu hỏi phân tích xét ba miền đất liền Việt Nam; nếu dùng `left join` sẽ kéo theo hơn 71% dòng biển không thuộc miền nào. |
| **Tháng cuối chưa đủ dữ liệu** (`8.134 dòng` đầu tháng 10/2026) | Lọc chặt trong đoạn `[2024-01-01 00:00:00, 2026-09-30 23:00:00]` (đủ 33 tháng trọn vẹn). | Tháng 10/2026 ở bản chính thức `"0001"` chỉ có 14 giờ; nếu giữ lại sẽ làm lệch thống kê tháng 10 và mùa thu. |

## Ket qua chinh

Các con số dưới đây trùng khớp hoàn toàn với `ket_qua/tom_tat.json` (giai đoạn **1/2024–9/2026**, **13.995.709** quan sát giờ–ô lưới trên **581** ô đất liền thuộc **34** tỉnh/thành phố):

- **Trả lời trực tiếp câu hỏi khung giờ tan tầm (`16:00–19:00`):** **Không** (`tan_tam_la_cao_nhat_toan_quoc = "Khong"`). Tần suất giờ mưa toàn quốc vào khung tan tầm chỉ đạt **29,35%**, đứng sau khung đỉnh **12:00–15:00** (**38,05%**).
- **Đỉnh tần suất theo từng miền:** Cả ba miền đều đạt đỉnh tần suất ở khung **12:00–15:00**, cao hơn rõ rệt so với khung **16:00–19:00**:
  - **Bắc Bộ:** đỉnh `12:00–15:00` đạt **36,92%** vs tan tầm `16:00–19:00` đạt **24,97%**.
  - **Trung Bộ:** đỉnh `12:00–15:00` đạt **38,59%** vs tan tầm `16:00–19:00` đạt **31,25%**.
  - **Nam Bộ:** đỉnh `12:00–15:00` đạt **38,72%** vs tan tầm `16:00–19:00` đạt **32,44%** *(riêng đỉnh đơn lẻ theo từng giờ rơi vào 15:00–16:00, ngay sát giờ tan tầm)*.
- **Phân hóa tổng thể 3 miền (24/7):**
  - Miền có **tần suất giờ mưa cao nhất**: **Bắc Bộ** (**29,81%**).
  - Miền có **cường độ mưa trung bình khi có mưa cao nhất**: **Trung Bộ** (**0,873 mm/giờ**).
- **Phát hiện tương quan ngược chiều giờ tan tầm (Nghịch lý Simpson trên 34 tỉnh):** Toàn quốc gần như không tương quan ($r = -0,05$), nhưng khi tách miền thì **Bắc Bộ tương quan âm mạnh ($r = -0,73$)** (miền núi mưa nhiều giờ nhưng nhẹ hạt, Đồng bằng sông Hồng mưa ít giờ nhưng nặng hạt), trái ngược hoàn toàn với **Nam Bộ tương quan dương mạnh ($r = +0,79$)** (Đông Nam Bộ và TP.HCM vừa mưa thường xuyên vừa nặng hạt nhất).

## Moi truong

- **Ngôn ngữ:** Python `3.12.3`
- **Hệ điều hành đã chạy thử:** Linux Mint 7.0.0-34-generic, Windows 11, MacOS 27.2
- **Thư viện chính:** `pandas==3.1.2`, `numpy==2.5.5`, `matplotlib==3.11.2`, `xarray==2026.12.0`, `h5netcdf==1.9.0`, `PyYAML==6.0.4`, `pytest==9.2.0` (chi tiết đầy đủ trong `requirements.txt`).
