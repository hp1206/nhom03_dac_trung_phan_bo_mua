"""Kiem thu cho mo-dun nap du lieu (nap_du_lieu va 3 lop BoNapDuLieu)."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
import xarray as xr

THU_MUC_SRC = Path(__file__).resolve().parents[1] / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dac_trung_mua import nap_du_lieu
from dac_trung_mua.cau_hinh import NapERA5, NapGeoNames, NapTinhMien
from dac_trung_mua.lop_co_so import LoiDuLieu, LoiThieuCot
from dac_trung_mua.nap import BoNapERA5, BoNapGeoNames, BoNapTinhMien

DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"

COT_GEONAMES = (
    "geonameid",
    "name",
    "asciiname",
    "alternatenames",
    "latitude",
    "longitude",
    "feature_class",
    "feature_code",
    "country_code",
    "cc2",
    "admin1_code",
    "admin2_code",
    "admin3_code",
    "admin4_code",
    "population",
    "elevation",
    "dem",
    "timezone",
    "modification_date",
)


@pytest.fixture
def quy_tac_geonames() -> NapGeoNames:
    """Tao cau hinh nap mau cho GeoNames."""
    return NapGeoNames(
        danh_sach_cot=COT_GEONAMES,
        cot_su_dung=(
            "geonameid",
            "asciiname",
            "latitude",
            "longitude",
            "feature_class",
            "feature_code",
            "country_code",
            "admin1_code",
            "population",
        ),
    )


@pytest.fixture
def quy_tac_era5() -> NapERA5:
    """Tao cau hinh nap mau cho ERA5."""
    return NapERA5(
        bien_phan_tich="tp",
        danh_sach_cot=("valid_time", "latitude", "longitude", "tp", "expver"),
        cot_su_dung=("valid_time", "latitude", "longitude", "tp", "expver"),
    )


@pytest.fixture
def quy_tac_tinh_mien() -> NapTinhMien:
    """Tao cau hinh nap mau cho bang tinh_mien.csv."""
    return NapTinhMien(
        danh_sach_cot=("ten_tinh", "ten_chuan", "vung_kt_xh", "mien", "mien_day_du"),
        cot_su_dung=("ten_tinh", "ten_chuan", "vung_kt_xh", "mien", "mien_day_du"),
    )


def _tao_era5_tam(duong_dan: Path, thoi_gian: list[str], ten_bien: str = "tp") -> Path:
    """Tao tep NetCDF4 nho trong tmp_path de kiem thu ca bien."""
    gia_tri = np.full((len(thoi_gian), 1, 2), 0.002, dtype=np.float32)
    ds = xr.Dataset(
        {
            ten_bien: (("valid_time", "latitude", "longitude"), gia_tri),
            "expver": (("valid_time",), np.array(["0001"] * len(thoi_gian), dtype="<U4")),
        },
        coords={
            "valid_time": pd.to_datetime(thoi_gian),
            "latitude": np.array([10.75], dtype=np.float32),
            "longitude": np.array([106.75, 107.0], dtype=np.float32),
        },
    )
    ds.to_netcdf(duong_dan, engine="h5netcdf")
    return duong_dan


def test_nap_du_lieu_era5_hop_le() -> None:
    """Doc tep NetCDF mau trong tests/du_lieu_mau/ qua ham cong khai nap_du_lieu."""
    df = nap_du_lieu(DU_LIEU_MAU / "era5_mau.nc")

    assert len(df) == 36
    assert {"valid_time", "latitude", "longitude", "tp", "expver"}.issubset(df.columns)


def test_nap_du_lieu_geonames_hop_le() -> None:
    """Doc tep GeoNames TSV mau, giu nguyen ma '00' va o trong."""
    df = nap_du_lieu(DU_LIEU_MAU / "geonames_mau.txt")

    assert len(df) == 9
    assert "00" in set(df["admin1_code"])
    assert "" in set(df["admin1_code"])


def test_nap_du_lieu_tinh_mien_hop_le() -> None:
    """Doc tep CSV mau UTF-8-SIG dung 6 tinh thuoc 3 mien."""
    df = nap_du_lieu(DU_LIEU_MAU / "tinh_mien_mau.csv")

    assert len(df) == 6
    assert set(df["mien"]) == {"Bac", "Trung", "Nam"}


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Ca bien: duong dan tep khong ton tai phai phat LoiDuLieu."""
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tmp_path / "khong_ton_tai.csv")


def test_nap_du_lieu_dinh_dang_khong_ho_tro(tmp_path: Path) -> None:
    """Ca bien: duoi tep khong ho tro (.json) phai phat LoiDuLieu."""
    tep = tmp_path / "la.json"
    tep.write_text("{}", encoding="utf-8")

    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep)


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Ca bien: bang CSV chi co tieu de (0 dong) va tep 0 byte phat LoiDuLieu."""
    tep_chi_td = tmp_path / "rong_dong.csv"
    tep_chi_td.write_text(
        "ten_tinh,ten_chuan,vung_kt_xh,mien,mien_day_du\n", encoding="utf-8-sig"
    )
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_chi_td)

    tep_0_byte = tmp_path / "rong_0b.txt"
    tep_0_byte.write_text("", encoding="utf-8")
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_0_byte)


def test_nap_du_lieu_thieu_cot_bat_buoc(
    quy_tac_era5: NapERA5, quy_tac_tinh_mien: NapTinhMien, tmp_path: Path
) -> None:
    """Ca bien: thieu bien 'tp' (ERA5) hoac thieu cot 'mien' (CSV) phat LoiThieuCot."""
    tep_nc = _tao_era5_tam(
        tmp_path / "thieu_tp.nc", ["2024-06-15 05:00:00"], ten_bien="t2m"
    )
    with pytest.raises(LoiThieuCot):
        BoNapERA5(quy_tac_era5).nap(tep_nc)

    tep_csv = tmp_path / "thieu_mien.csv"
    tep_csv.write_text(
        "ten_tinh,ten_chuan,vung_kt_xh\nHà Nội,ha noi,Đồng bằng sông Hồng\n",
        encoding="utf-8-sig",
    )
    with pytest.raises(LoiThieuCot):
        BoNapTinhMien(quy_tac_tinh_mien).nap(tep_csv)


def test_nap_du_lieu_khong_ghi_tep(tmp_path: Path) -> None:
    """Dieu kien 2 muc 5.2: nap_du_lieu khong tao hay ghi them tep nao."""
    tep_csv = tmp_path / "tinh_mien.csv"
    tep_csv.write_text(
        (DU_LIEU_MAU / "tinh_mien_mau.csv").read_text(encoding="utf-8-sig"),
        encoding="utf-8-sig",
    )
    truoc = sorted(p.name for p in tmp_path.iterdir())
    _ = nap_du_lieu(tep_csv)
    sau = sorted(p.name for p in tmp_path.iterdir())

    assert truoc == sau


def test_nap_era5_nap_nhieu_va_bang_rong(
    quy_tac_era5: NapERA5, tmp_path: Path
) -> None:
    """Kiem tra BoNapERA5.nap_nhieu ghep nhieu tep va bao LoiDuLieu khi 0 dong."""
    tep_1 = _tao_era5_tam(tmp_path / "e1.nc", ["2024-06-15 05:00:00"])
    tep_2 = _tao_era5_tam(tmp_path / "e2.nc", ["2024-06-15 06:00:00"])
    df = BoNapERA5(quy_tac_era5).nap_nhieu([tep_1, tep_2])
    assert len(df) == 4

    tep_rong = _tao_era5_tam(tmp_path / "rong.nc", [])
    with pytest.raises(LoiDuLieu):
        BoNapERA5(quy_tac_era5).nap(tep_rong)


def test_nap_geonames_lop_truu_tuong(quy_tac_geonames: NapGeoNames) -> None:
    """Kiem tra thuoc tinh ten_nguon va __repr__ tren lop con BoNapGeoNames."""
    bo_nap = BoNapGeoNames(quy_tac_geonames)
    assert bo_nap.ten_nguon == "GeoNames"
    assert "BoNapGeoNames" in repr(bo_nap)


def test_bo_tai_era5_dung_bo_dem_san_co(tmp_path: Path) -> None:
    """Kiem tra BoTaiERA5 dung bo dem san co ma khong goi mang hay cdsapi."""
    from dac_trung_mua.cau_hinh import CacGiaiDoanERA5, KhungToaDoERA5, TaiApiERA5
    from dac_trung_mua.nap import BoTaiERA5

    tep_dem = tmp_path / "era5_2024.nc"
    tep_dem.write_bytes(b"du lieu bo dem")
    quy_tac = TaiApiERA5(
        dataset="reanalysis-era5-single-levels",
        bien_phan_tich="total_precipitation",
        dinh_dang="netcdf",
        khung_toa_do=KhungToaDoERA5(bac=23.5, tay=102.0, nam=8.5, dong=110.0),
        cac_giai_doan=(
            CacGiaiDoanERA5(nam=2024, thang=(1, 2), tep_dich=Path("era5_2024.nc")),
        ),
    )
    bo_tai = BoTaiERA5(quy_tac)
    ds_tep = bo_tai.dam_bao_du_lieu(thu_muc_goc=tmp_path)

    assert ds_tep == [tep_dem]
    assert "BoTaiERA5" in repr(bo_tai)
