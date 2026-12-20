"""Kiem thu cho mo-dun phan tich (tong_hop, tra_loi_cau_hoi va BoHopNhat)."""

from pathlib import Path
import sys

import pandas as pd
import pytest

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dac_trung_mua import lam_sach, nap_du_lieu, tong_hop, tra_loi_cau_hoi
from dac_trung_mua.cau_hinh import CauHinh
from dac_trung_mua.lop_co_so import LoiDuLieu, LoiThieuCot
from dac_trung_mua.phan_tich import BoHopNhat

DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


@pytest.fixture
def bang_phan_tich_mau() -> pd.DataFrame:
    """Tao bang du lieu da hop nhat nho voi dap so tinh tay chinh xac.

    Theo quy uoc tich luy 1h cua ERA5 (valid_time - 1h = gio bat dau mua):
    - 13:00, 14:00 -> gio = 12, 13 (khung 12:00-16:00)
    - 17:00, 18:00 -> gio = 16, 17 (khung 16:00-19:00 tan tam)
    - Bac (4 dong): 2/4 gio mua = 50.0%, cuong do TB khi mua = (2+4)/2 = 3.0 mm/h.
    - Trung (4 dong): 3/4 gio mua = 75.0%, cuong do TB khi mua = (1+3+1)/3 = 1.6667 mm/h.
    - Nam (4 dong): 3/4 gio mua = 75.0%, cuong do TB khi mua = (5+5+2)/3 = 4.0 mm/h.
    - Toan quoc: 12:00-16:00 = 6/6 (100%) > 16:00-19:00 = 2/6 (33.33%) -> tan tam KHONG cao nhat.
    """
    return pd.DataFrame(
        {
            "valid_time": pd.to_datetime(
                [
                    "2024-06-15 13:00:00",
                    "2024-06-15 14:00:00",
                    "2024-06-15 17:00:00",
                    "2024-06-15 18:00:00",
                    "2024-06-15 13:00:00",
                    "2024-06-15 14:00:00",
                    "2024-06-15 17:00:00",
                    "2024-06-15 18:00:00",
                    "2024-06-15 13:00:00",
                    "2024-06-15 14:00:00",
                    "2024-06-15 17:00:00",
                    "2024-06-15 18:00:00",
                ]
            ),
            "latitude": [21.0] * 4 + [16.5] * 4 + [10.75] * 4,
            "longitude": [105.75] * 4 + [107.5] * 4 + [106.75] * 4,
            "tp": [2.0, 4.0, 0.0, 0.05, 1.0, 3.0, 1.0, 0.0, 5.0, 5.0, 2.0, 0.0],
            "mien": ["Bac"] * 4 + ["Trung"] * 4 + ["Nam"] * 4,
            "ten_tinh": ["Hà Nội"] * 4 + ["Huế"] * 4 + ["Thành phố Hồ Chí Minh"] * 4,
            "ten_chuan": ["ha noi"] * 4 + ["hue"] * 4 + ["ho chi minh"] * 4,
            "vung_kt_xh": ["Đồng bằng sông Hồng"] * 4
            + ["Bắc Trung Bộ"] * 4
            + ["Đông Nam Bộ"] * 4,
        }
    )


def test_tong_hop_theo_mien_hop_le(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Kiem tra tong_hop tinh dung tan suat (%) va cuong do TB khi mua theo mien."""
    kq = tong_hop(bang_phan_tich_mau, ["mien"]).set_index("mien")

    assert pytest.approx(float(kq.loc["Bac", "tan_suat_mua_pct"]), abs=1e-4) == 50.0
    assert pytest.approx(float(kq.loc["Bac", "cuong_do_tb_gio_mua_mm"]), abs=1e-4) == 3.0
    assert pytest.approx(float(kq.loc["Nam", "tan_suat_mua_pct"]), abs=1e-4) == 75.0
    assert pytest.approx(float(kq.loc["Nam", "cuong_do_tb_gio_mua_mm"]), abs=1e-4) == 4.0


def test_tong_hop_theo_mien_va_khung_gio_hop_le(
    bang_phan_tich_mau: pd.DataFrame,
) -> None:
    """Kiem tra tong_hop theo cot dan xuat khung_gio sinh tu dong tu valid_time."""
    kq = tong_hop(bang_phan_tich_mau, ["mien", "khung_gio"])

    assert len(kq) == 6
    assert set(kq["khung_gio"].astype(str)) == {"12:00-16:00", "16:00-19:00"}


def test_tong_hop_bang_rong() -> None:
    """Ca bien: tong_hop tren bang rong phai phat LoiDuLieu."""
    df_rong = pd.DataFrame(columns=["valid_time", "tp", "mien"])
    with pytest.raises(LoiDuLieu):
        tong_hop(df_rong, ["mien"])


def test_tong_hop_thieu_cot_bat_buoc(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: nhom theo cot khong ton tai phai phat LoiThieuCot."""
    with pytest.raises(LoiThieuCot):
        tong_hop(bang_phan_tich_mau, ["cot_khong_ton_tai"])


def test_tong_hop_danh_sach_theo_rong(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: tham so theo=[] phai phat LoiDuLieu."""
    with pytest.raises(LoiDuLieu):
        tong_hop(bang_phan_tich_mau, [])


def test_tra_loi_cau_hoi_hop_le(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Kiem tra tra_loi_cau_hoi tra ve du >= 3 khoa so/chuoi va dung ket luan."""
    kq = tra_loi_cau_hoi(bang_phan_tich_mau)

    assert len(kq) >= 3
    assert all(isinstance(v, (int, float, str)) for v in kq.values())
    assert kq["khung_gio_dinh_nam"] == "12:00-16:00"
    assert kq["khung_gio_dinh_toan_quoc"] == "12:00-16:00"
    assert kq["tan_tam_la_cao_nhat_toan_quoc"] == "Khong"


def test_tra_loi_cau_hoi_bang_rong() -> None:
    """Ca bien: tra_loi_cau_hoi voi bang rong phai phat LoiDuLieu."""
    df_rong = pd.DataFrame(columns=["valid_time", "tp", "mien"])
    with pytest.raises(LoiDuLieu):
        tra_loi_cau_hoi(df_rong)


def test_tra_loi_cau_hoi_thieu_cot_mien(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: thieu cot 'mien' phai phat LoiThieuCot."""
    with pytest.raises(LoiThieuCot):
        tra_loi_cau_hoi(bang_phan_tich_mau.drop(columns=["mien"]))


def test_hop_nhat_xu_ly_khoa_khong_khop() -> None:
    """Kiem tra BoHopNhat loai diem bien khong khop GeoNames va gan dung mien."""
    cfg = CauHinh.mac_dinh()
    era5_s = lam_sach(nap_du_lieu(DU_LIEU_MAU / "era5_mau.nc"))
    gn_s = lam_sach(nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt"))
    tm = nap_du_lieu(DU_LIEU_MAU / "tinh_mien_mau.csv")

    hop = BoHopNhat(cfg.phan_tich).hop_nhat(era5_s, gn_s, tm)

    # era5_mau co 6 o luoi x 6 gio = 36 dong; chi 2 o (21.0,105.75) va (10.75,106.75) khop gn_s
    assert len(hop) == 12
    assert set(hop["mien"]) == {"Bac", "Nam"}
    assert {"gio", "thang", "khung_gio", "co_mua"}.issubset(hop.columns)


def test_tong_hop_tp_toan_thieu(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: cot tp toan NaN hoac khong phai so phai phat LoiDuLieu."""
    df_loi = bang_phan_tich_mau.copy()
    df_loi["tp"] = "khong_phai_so"
    with pytest.raises(LoiDuLieu):
        tong_hop(df_loi, ["mien"])


def test_tra_loi_cau_hoi_mien_khong_hop_le(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: cot mien toan NaN hoac ngoai cau hinh phai phat LoiDuLieu."""
    df_loi = bang_phan_tich_mau.copy()
    df_loi["mien"] = "MienLa"
    with pytest.raises(LoiDuLieu):
        tra_loi_cau_hoi(df_loi)


def test_tong_hop_mot_mien_khong_mua(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: khi 1 mien co 0 gio mua, 4 cot cuong do phai la 0.0 chu khong phai NaN."""
    df_kho = bang_phan_tich_mau.copy()
    df_kho.loc[df_kho["mien"] == "Trung", "tp"] = 0.0
    kq = tong_hop(df_kho, ["mien"])

    dong_trung = kq.loc[kq["mien"].astype(str) == "Trung"].iloc[0]
    for cot in (
        "cuong_do_tb_gio_mua_mm",
        "cuong_do_trung_vi_mm",
        "cuong_do_p90_mm",
        "do_lech_chuan_mm",
    ):
        assert dong_trung[cot] == 0.0


def test_tong_hop_valid_time_thieu_mot_dong(bang_phan_tich_mau: pd.DataFrame) -> None:
    """Ca bien: 1 dong valid_time loi trong bang phai phat LoiDuLieu, khong vo int8."""
    df_loi = bang_phan_tich_mau.copy()
    df_loi.loc[0, "valid_time"] = pd.NaT
    with pytest.raises(LoiDuLieu):
        tong_hop(df_loi, ["mien"])


def test_hop_nhat_tinh_mien_thieu_cot_ten_tinh() -> None:
    """Ca bien: tinh_mien thieu cot ten_tinh phai phat LoiThieuCot thay vi KeyError."""
    cfg = CauHinh.mac_dinh()
    era5_s = lam_sach(nap_du_lieu(DU_LIEU_MAU / "era5_mau.nc"))
    gn_s = lam_sach(nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt"))
    tm = nap_du_lieu(DU_LIEU_MAU / "tinh_mien_mau.csv").drop(columns=["ten_tinh"])

    with pytest.raises(LoiThieuCot):
        BoHopNhat(cfg.phan_tich).hop_nhat(era5_s, gn_s, tm)


