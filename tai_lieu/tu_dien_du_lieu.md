# Từ điển dữ liệu — Nhóm 03 (Đặc trưng phân bố mưa Việt Nam)

Tài liệu mô tả đầy đủ kiểu dữ liệu, đơn vị, khoảng giá trị thực tế và ý nghĩa của từng biến/cột trong **3 nguồn dữ liệu đầu vào** (`ERA5`, `GeoNames`, `tinh_mien.csv`) cùng **các cột dẫn xuất và bảng kết quả** sau quá trình làm sạch, hợp nhất và phân tích.

---

## 1. Dữ liệu ERA5 (`data/raw/era5_vn_tp_2024.nc`, `2025.nc`, `2026.nc`)

- **Quy mô thô:** `51.991.764` dòng × `6` biến gốc.

| Tên biến | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa & Đặc điểm |
| :--- | :--- | :--- | :--- | :--- |
| `valid_time` | `datetime64[ns]` | Giờ (`UTC`) | `2024-01-01 00:00:00` đến `2026-12-12 03:00:00` | Thời điểm hiệu lực của dữ liệu theo múi giờ chuẩn quốc tế (UTC), ghi nhận liên tục từng giờ. |
| `latitude` | `float64` | Độ Bắc (`°N`) | `8,5` đến `23,5` | Vĩ độ Bắc, trải dài từ vùng mũi Cà Mau (`8,5°N`) đến cực Bắc Hà Giang/Tuyên Quang (`23,5°N`), bước nhảy lưới `0,25°`. |
| `longitude` | `float64` | Độ Đông (`°E`) | `102,0` đến `110,0` | Kinh độ Đông, trải dài từ cực Tây Điện Biên (`102,0°E`) ra vùng biển Hoàng Sa/miền Trung (`110,0°E`), bước nhảy lưới `0,25°`. |
| `tp` | `float32` / `float64` | Mét (`m`) | `0,0` đến `0,059767` (`m`) | *Total Precipitation* (tổng lượng mưa tích lũy trong 1 giờ **kết thúc tại `valid_time`**), bao gồm cả mưa đối lưu và mưa diện rộng. |
| `number` | `int64` | Không có | `0` *(giá trị không đổi)* | Chỉ số thành viên tổ hợp (*ensemble member*). Giá trị bằng `0` thể hiện dữ liệu tái phân tích độ phân giải cao đơn lẻ (HRES). |
| `expver` | `str` | Không có | `"0001"` và `"0005"` | *Experiment Version* (phiên bản dữ liệu). `"0001"` là dữ liệu ERA5 chính thức đã kiểm định; `"0005"` là bản cập nhật gần thời gian thực, chưa kiểm định (ERA5T). |

---

## 2. Dữ liệu GeoNames (`data/raw/VN.txt`)

- **Quy mô thô:** `67.170` dòng × `19` cột gốc (TSV không tiêu đề; đánh dấu `✓` ở **9 cột sử dụng**).

| Tên cột | Dùng | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa & Đặc điểm |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `geonameid` | ✓ | `str` / `int` | Không có | Chuỗi số nguyên dương | Mã định danh duy nhất của địa danh trong hệ thống GeoNames. |
| `name` | | `str` | Không có | Chuỗi UTF-8 | Tên địa danh có dấu tiếng Việt. |
| `asciiname` | ✓ | `str` | Không có | Chuỗi ASCII không dấu | Tên địa danh dạng ASCII không dấu. |
| `alternatenames` | | `str` | Không có | Danh sách phân tách bằng dấu phẩy (hoặc rỗng) | Các tên gọi thay thế / đa ngôn ngữ của địa danh. |
| `latitude` | ✓ | `float64` | Độ Bắc (`°N`) | `7,89184` đến `23,36667` | Vĩ độ của địa danh theo hệ tọa độ WGS84. |
| `longitude` | ✓ | `float64` | Độ Đông (`°E`) | `-104,96942` đến `115,80273` | Kinh độ của địa danh theo hệ tọa độ WGS84 (tệp thô có cả giá trị kinh độ âm và các điểm hải đảo `> 110°E`). |
| `feature_class` | ✓ | `str` | Không có | `A`, `H`, `L`, `P`, `R`, `S`, `T`, `U`, `V` | Nhóm đối tượng địa lý cấp 1 (giải thích chi tiết ở bảng bên dưới). |
| `feature_code` | ✓ | `str` | Không có | VD: `ADM1`, `PPL`, `PPLA`, `PPLC`, `PPLH` | Mã phân loại chi tiết đối tượng địa lý (ví dụ mã `ADM1` là đơn vị hành chính cấp tỉnh, các mã kết thúc bằng `"H"` là địa danh lịch sử). |
| `country_code` | ✓ | `str` | Không có | Các mã ISO 3166-1 alpha-2 (chủ yếu là `"VN"`) | Mã quốc gia theo chuẩn ISO 3166-1 alpha-2. |
| `cc2` | | `str` | Không có | Mã quốc gia bổ sung hoặc rỗng | Mã quốc gia phụ đối với địa danh vùng biên giới. |
| `admin1_code` | ✓ | `str` | Không có | 34 mã tỉnh hợp lệ; có `16` ô rỗng và `304` mã `"00"` | Mã đơn vị hành chính cấp 1 (tỉnh/TP) theo GeoNames; mã `"00"` thể hiện chưa xác định đơn vị hành chính. |
| `admin2_code` | | `str` | Không có | Chuỗi mã hoặc rỗng | Mã đơn vị hành chính cấp 2 (quận/huyện). |
| `admin3_code` | | `str` | Không có | Chuỗi mã hoặc rỗng | Mã đơn vị hành chính cấp 3 (phường/xã). |
| `admin4_code` | | `str` | Không có | Chuỗi mã hoặc rỗng | Mã đơn vị hành chính cấp 4. |
| `population` | ✓ | `int64` | Người | `0` đến `101.598.527` | Dân số ước tính của địa danh. |
| `elevation` | | `float64` | Mét (`m`) | Số thực hoặc rỗng (đa số rỗng) | Độ cao địa danh so với mực nước biển. |
| `dem` | | `int64` | Mét (`m`) | Số nguyên hoặc `-9999` (khuyết) | Độ cao địa hình từ mô hình số SRTM3/GTOPO30. |
| `timezone` | | `str` | Không có | Chủ yếu là `"Asia/Ho_Chi_Minh"`, `"Asia/Bangkok"` hoặc rỗng | Tên múi giờ chuẩn IANA của địa danh. |
| `modification_date` | | `str` (`date`) | Không có | Định dạng `YYYY-MM-DD` | Ngày cập nhật bản ghi gần nhất trên GeoNames. |

### Giải thích mã phân loại `feature_class` (GeoNames)

| Mã | Nhóm đối tượng | Ví dụ |
| :---: | :--- | :--- |
| `A` | Khu vực hành chính | Quốc gia, tỉnh, thành phố |
| `P` | Khu dân cư | Thành phố, thị trấn, làng |
| `H` | Đối tượng thủy văn | Sông, hồ, suối |
| `L` | Địa điểm hoặc khu vực | Công viên |
| `R` | Giao thông | Đường, đường sắt |
| `S` | Địa điểm hoặc công trình | Tòa nhà, trang trại |
| `T` | Địa hình tự nhiên | Núi, đồi, đá |
| `U` | Đối tượng dưới biển | Địa hình đáy biển |
| `V` | Thảm thực vật | Rừng, vùng cây bụi |

---

## 3. Bảng tra cứu tỉnh – vùng – miền (`data/external/tinh_mien.csv`)

- **Quy mô:** `34` dòng × `5` cột (danh mục 34 tỉnh/thành phố Việt Nam sau sáp nhập).

| Tên cột | Kiểu dữ liệu | Đơn vị | Khoảng giá trị / Miền giá trị | Ý nghĩa & Đặc điểm |
| :--- | :--- | :--- | :--- | :--- |
| `ten_tinh` | `str` | Không có | 34 tỉnh/TP (VD: `"Hà Nội"`, `"Thành phố Hồ Chí Minh"`) | Tên đầy đủ có dấu tiếng Việt của tỉnh/thành phố. |
| `ten_chuan` | `str` | Không có | 34 chuỗi không dấu, chữ thường duy nhất (VD: `"ha noi"`, `"hue"`, `"ho chi minh"`) | Tên tỉnh/thành phố dạng chữ thường, không dấu. |
| `vung_kt_xh` | `str` | Không có | 6 vùng KT–XH | Phân vùng kinh tế–xã hội: `Trung du và miền núi phía Bắc`, `Đồng bằng sông Hồng`, `Bắc Trung Bộ`, `Duyên hải Nam Trung Bộ và Tây Nguyên`, `Đông Nam Bộ`, `Đồng bằng sông Cửu Long`. |
| `mien` | `str` | Không có | `"Bac"`, `"Trung"`, `"Nam"` | Mã miền rút gọn không dấu. |
| `mien_day_du` | `str` | Không có | `"Bắc Bộ"`, `"Trung Bộ"`, `"Nam Bộ"` | Tên miền đầy đủ có dấu tiếng Việt. |

---

## 4. Cột dẫn xuất sau làm sạch, hợp nhất & bảng kết quả (`ket_qua/bang/*.csv`)

- **Bảng hợp nhất (`data/processed/du_lieu_hop_nhat.pkl`):** `13.995.709` dòng (`581` ô lưới đất liền trong khung `102°E–110°E` × giai đoạn `1/2024–9/2026`).

| Tên cột | Xuất hiện ở | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa & Đặc điểm |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `latitude_grid` | GeoNames sạch | `float64` | Độ Bắc (`°N`) | `8,5` đến `23,25` (bước `0,25°`) | Vĩ độ làm tròn về tâm ô lưới `0,25°` để ghép 1–1 với `latitude` của ERA5. |
| `longitude_grid` | GeoNames sạch | `float64` | Độ Đông (`°E`) | `102,25` đến `114,0` *(đất liền ERA5: `102,25`–`109,5`)* | Kinh độ làm tròn về tâm ô lưới `0,25°` để ghép 1–1 với `longitude` của ERA5. |
| `so_diem` | GeoNames sạch | `int64` | Địa danh | `≥ 1` | Số địa danh GeoNames thuộc tỉnh đại diện trong ô lưới `0,25°` (tiêu chí ưu tiên số 1 khi khử trùng ô biên giới). |
| `tong_population` | GeoNames sạch | `int64` | Người | `≥ 0` | Tổng dân số các địa danh thuộc tỉnh đại diện trong ô lưới (tiêu chí ưu tiên số 2 khi `so_diem` bằng nhau). |
| `gio` | Bảng hợp nhất | `int8` | Giờ | `0` đến `23` | Giờ bắt đầu của khoảng mưa 1 giờ theo `UTC+7`, trích từ `valid_time - 1 giờ` (mốc `x` tương ứng `[x:00, x+1:00)`). |
| `thang` | Bảng hợp nhất | `int8` | Tháng | `1` đến `12` | Tháng trong năm theo `valid_time - 1 giờ` (`UTC+7`), phục vụ phân tích mùa vụ. |
| `khung_gio` | Bảng hợp nhất | `category` | Không có | 6 khung giờ có thứ tự | Phân nhóm 24 giờ chuẩn vật lý (`00:00-04:00`, `04:00-08:00`, `08:00-12:00`, `12:00-16:00`, `16:00-19:00` gồm 3 giờ tan tầm, `19:00-24:00`). |
| `co_mua` | Bảng hợp nhất | `bool` | Không có | `True` / `False` | Cờ xác định giờ có mưa theo ngưỡng khí tượng cấu hình (`tp >= 0,1 mm/giờ`). |
| `so_gio_quan_trac` | `ket_qua/bang/*.csv` | `int64` | Lượt giờ | `≥ 1` | Tổng số quan sát giờ–ô lưới trong từng nhóm thống kê. |
| `so_gio_mua` | `ket_qua/bang/*.csv` | `int64` | Lượt giờ | `0` đến `so_gio_quan_trac` | Số quan sát giờ–ô lưới ghi nhận `co_mua == True` trong nhóm. |
| `tan_suat_mua_pct` | `ket_qua/bang/*.csv` | `float64` | `%` | `0,0` đến `100,0` | Tỷ lệ giờ xuất hiện mưa (`so_gio_mua / so_gio_quan_trac × 100`), làm tròn 4 chữ số thập phân. |
| `cuong_do_tb_chung_mm` | `ket_qua/bang/*.csv` | `float64` | `mm/giờ` | `≥ 0,0` | Lượng mưa trung bình tính trên toàn bộ số giờ quan trắc (kể cả giờ không mưa). |
| `cuong_do_tb_gio_mua_mm` | `ket_qua/bang/*.csv` | `float64` | `mm/giờ` | `≥ 0,1` *(hoặc `0,0` nếu không mưa)* | Cường độ lượng mưa trung bình chỉ tính riêng trên các giờ có mưa (`co_mua == True`). |
| `cuong_do_trung_vi_mm` | `ket_qua/bang/*.csv` | `float64` | `mm/giờ` | `≥ 0,1` *(hoặc `0,0` nếu không mưa)* | Trung vị (median) cường độ mưa khi có mưa, ít bị kéo lệch bởi mưa cực đoan. |
| `cuong_do_p90_mm` | `ket_qua/bang/*.csv` | `float64` | `mm/giờ` | `≥ 0,1` *(hoặc `0,0` nếu không mưa)* | Phân vị thứ 90 (P90) của cường độ mưa khi có mưa, phản ánh ngưỡng mưa lớn. |
| `do_lech_chuan_mm` | `ket_qua/bang/*.csv` | `float64` | `mm/giờ` | `≥ 0,0` | Độ lệch chuẩn của cường độ mưa khi có mưa, đo mức độ phân tán cường độ. |
