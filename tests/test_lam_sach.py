"""Kiem thu cho mo-dun lam sach (lam_sach, thong_ke_lam_sach va ca bien)."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dac_trung_mua import lam_sach, nap_du_lieu, thong_ke_lam_sach
from dac_trung_mua.lop_co_so import LoiDuLieu, LoiThieuCot

DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"
BON_KHOA_THONG_KE = {
    "gia_tri_thieu",
    "ban_ghi_trung",
    "kieu_sai",
    "danh_muc_chuan_hoa",
}


def _tao_era5_ban() -> pd.DataFrame:
    """Tao bang ERA5 nho co du 4 khuyet tat de kiem thu bat bien tinh tay.

    Chi tiet tinh tay tren 7 dong dau vao:
    - Dong 0: hop le, expver='0001', tp=0.002 m -> 2.0 mm.
    - Dong 1: trung khoa voi dong 0 (ban_ghi_trung = 1).
    - Dong 2: expver='0005' ban tam thoi -> loai (khong tinh vao 4 khuyet tat).
    - Dong 3: tp=NaN (gia_tri_thieu = 1).
    - Dong 4: tp=-5e-7 m (-0.0005 mm, nhieu am nho trong [-0.001, 0) -> ep ve 0.0 mm).
    - Dong 5: tp='khong_so' (kieu_sai = 1).
    - Dong 6: valid_time='2024-06-15 06:00:00', tp=0.001 m (hop le).
    """
    return pd.DataFrame(
        {
            "valid_time": [
                "2024-06-15 05:00:00",
                "2024-06-15 05:00:00",
                "2024-06-15 05:00:00",
                "2024-06-15 07:00:00",
                "2024-06-15 08:00:00",
                "2024-06-15 09:00:00",
                "2024-06-15 06:00:00",
            ],
            "latitude": [21.0, 21.0, 21.0, 21.0, 21.0, 21.0, 21.0],
            "longitude": [105.75, 105.75, 105.75, 105.75, 105.75, 105.75, 105.75],
            "tp": [0.002, 0.002, 0.003, np.nan, -5e-7, "khong_so", 0.001],
            "expver": ["0001", "0001", "0005", "0001", "0001", "0001", "0001"],
        }
    )


def test_lam_sach_era5_hop_le() -> None:
    """Lam sach ERA5: doi m->mm, bu +7h, giu expver chinh thuc, ep nhieu am ve 0."""
    df_tho = _tao_era5_ban()
    df_sach = lam_sach(df_tho)

    assert len(df_sach) == 3
    assert list(df_sach.columns) == ["valid_time", "latitude", "longitude", "tp"]
    assert (df_sach["tp"] >= 0.0).all()
    theo_tg = df_sach.set_index("valid_time")["tp"]
    assert pytest.approx(float(theo_tg.loc[pd.Timestamp("2024-06-15 12:00:00")]), rel=1e-5) == 2.0
    assert pytest.approx(float(theo_tg.loc[pd.Timestamp("2024-06-15 15:00:00")]), abs=1e-9) == 0.0


def test_lam_sach_geonames_hop_le() -> None:
    """Lam sach GeoNames: chuan hoa ten tinh va khu trung o luoi 0.25 do."""
    df_tho = nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt")
    df_sach = lam_sach(df_tho)

    assert len(df_sach) == 3
    assert set(df_sach["ten_chuan"]) == {"ha noi", "hue", "ho chi minh"}
    assert not df_sach.duplicated(subset=["latitude_grid", "longitude_grid"]).any()


def test_lam_sach_khong_sua_df_goc_va_tai_lap() -> None:
    """Dieu kien 3 muc 5.2: khong sua df dau vao va goi 2 lan cho ket qua bang nhau."""
    df_tho = nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt")
    ban_luu = df_tho.copy(deep=True)

    lan_1 = lam_sach(df_tho)
    lan_2 = lam_sach(df_tho)

    pd.testing.assert_frame_equal(df_tho, ban_luu)
    pd.testing.assert_frame_equal(lan_1, lan_2)


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1 (muc 5.5): bang rong phai phat LoiDuLieu."""
    df_rong = pd.DataFrame(
        columns=["valid_time", "latitude", "longitude", "tp", "expver"]
    )
    with pytest.raises(LoiDuLieu):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2 (muc 5.5): bang thieu cot su dung phai phat LoiThieuCot."""
    df_thieu = pd.DataFrame(
        {
            "valid_time": ["2024-06-15 05:00:00"],
            "latitude": [21.0],
            "longitude": [105.75],
            "expver": ["0001"],
        }
    )
    with pytest.raises(LoiThieuCot):
        lam_sach(df_thieu)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3 (muc 5.5): cot toan NaN hoac chuoi rong phai phat LoiDuLieu."""
    df_toan_nan = pd.DataFrame(
        {
            "valid_time": ["2024-06-15 05:00:00", "2024-06-15 06:00:00"],
            "latitude": [21.0, 21.0],
            "longitude": [105.75, 105.75],
            "tp": [np.nan, np.nan],
            "expver": ["0001", "0001"],
        }
    )
    with pytest.raises(LoiDuLieu):
        lam_sach(df_toan_nan)


def test_thong_ke_lam_sach_bat_bien_geonames() -> None:
    """Kiem thu bat bien (muc 5.5): doi chieu voi dap so tinh tay tren geonames_mau.txt."""
    truoc = nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt")
    sau = lam_sach(truoc)

    tk = thong_ke_lam_sach(truoc, sau)

    assert set(tk.keys()) == BON_KHOA_THONG_KE
    assert all(isinstance(v, int) for v in tk.values())
    assert tk == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 2,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 3,
    }


def test_thong_ke_lam_sach_bat_bien_era5() -> None:
    """Kiem thu bat bien tren bang ERA5 ban nhan tao da biet truoc dap so."""
    truoc = _tao_era5_ban()
    sau = lam_sach(truoc)

    tk = thong_ke_lam_sach(truoc, sau)

    assert set(tk.keys()) == BON_KHOA_THONG_KE
    assert tk == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 0,
    }


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Ca bien: thong_ke_lam_sach voi bang truoc rong phai phat LoiDuLieu."""
    df_rong = pd.DataFrame(
        columns=["valid_time", "latitude", "longitude", "tp", "expver"]
    )
    with pytest.raises(LoiDuLieu):
        thong_ke_lam_sach(df_rong, df_rong)
