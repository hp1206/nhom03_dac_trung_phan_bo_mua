import csv
from pathlib import Path

import pandas as pd
import xarray as xr

from .cau_hinh import CauHinh, NapERA5, NapGeoNames, NapTinhMien
from .lop_co_so import BoNapDuLieu, LoiDuLieu

class BoNapGeoNames(BoNapDuLieu):
    """Bo nap du lieu GeoNames tu tep TXT."""
    def __init__(self, quy_tac: NapGeoNames) -> None:
        super().__init__("GeoNames")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong,
                sai bang ma hoac khong doc duoc.
            LoiThieuCot: khi tep thieu mot hoac nhieu cot can dung.
        """
        tep = self.kiem_tra_tep(duong_dan)
        ten_cot = self._quy_tac.danh_sach_cot

        try:
            df = pd.read_csv(
                tep,
                sep="\t",
                header=None,
                names=ten_cot,
                dtype=str,
                keep_default_na=False,
                quoting=csv.QUOTE_NONE,
                encoding="utf-8"
            )
        except (
            OSError,
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError,
        ) as exc:
            raise LoiDuLieu(f"Khong the doc tep {tep}: {exc}") from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")

        return df[list(self._quy_tac.cot_su_dung)].copy()

class BoNapERA5(BoNapDuLieu):
    """Bo nap du lieu cho du lieu ERA5."""

    def __init__(self, quy_tac: NapERA5) -> None:
        super().__init__("ERA5")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep .nc va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu ERA5 dinh dang .nc.

        Tra ve:
            Bang DataFrame chua cac cot su dung theo cau hinh.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong
                hoac khong doc duoc.
            LoiThieuCot: khi tep thieu mot hoac nhieu cot su dung.
        """
        tep = self.kiem_tra_tep(duong_dan)

        try:
            with xr.open_dataset(tep, engine="h5netcdf") as ds:
                df = ds.to_dataframe().reset_index()
        except (OSError, ValueError, RuntimeError) as exc:
            raise LoiDuLieu(
                f"Khong the doc tep ERA5 {tep}: {exc}"
            ) from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")
        
        return df[list(self._quy_tac.cot_su_dung)].copy()
    
    
class BoNapTinhMien(BoNapDuLieu):
    """Bo nap bang tra cuu tinh - vung - mien tu tep CSV."""

    def __init__(self, quy_tac: NapTinhMien) -> None:
        super().__init__("TinhMien")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc tep tinh_mien.csv tho va kiem tra du cot can dung.

        Tham so:
            duong_dan: duong dan toi tep CSV bang tra cuu tinh - mien.

        Tra ve:
            Bang DataFrame chua du lieu tho cua cac cot su dung.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong,
                sai bang ma hoac khong doc duoc.
            LoiThieuCot: khi tep thieu mot hoac nhieu cot can dung.
        """
        tep = self.kiem_tra_tep(duong_dan)

        try:
            df = pd.read_csv(
                tep,
                encoding="utf-8-sig",
                dtype=str,
                keep_default_na=False,
            )
        except (
            OSError,
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError,
        ) as exc:
            raise LoiDuLieu(f"Khong the doc tep {tep}: {exc}") from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")
                
        return df[list(self._quy_tac.cot_su_dung)].copy()
    
def _doc_cau_hinh_mac_dinh() -> CauHinh:
    """Tim va doc tep cau_hinh.yaml tu thu muc hien tai hoac goc du an."""
    tep_hien_tai = Path("cau_hinh.yaml")
    if tep_hien_tai.is_file():
        return CauHinh.tu_yaml(tep_hien_tai)
    tep_goc = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
    return CauHinh.tu_yaml(tep_goc)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tho tu tep (.nc, .txt hoac .csv) va tra ve DataFrame.

    Tham so:
        duong_dan: duong dan tuong doi toi tep du lieu tho can nap.

    Tra ve:
        Bang pandas.DataFrame chua du lieu tho cua cac cot su dung.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc tep cau_hinh.yaml.
        LoiDuLieu: khi tep khong ton tai, sai dinh dang hoac khong doc duoc.
        LoiThieuCot: khi tep thieu mot hoac nhieu cot su dung theo cau hinh.
    """
    tep = BoNapDuLieu.kiem_tra_tep(duong_dan)
    cfg = _doc_cau_hinh_mac_dinh()

    match tep.suffix.lower():
        case ".nc":
            bo_nap: BoNapDuLieu = BoNapERA5(cfg.nap.era5)
        case ".txt":
            bo_nap = BoNapGeoNames(cfg.nap.geonames)
        case ".csv":
            bo_nap = BoNapTinhMien(cfg.nap.tinh_mien)
        case _:
            raise LoiDuLieu(
                f"Khong ho tro dinh dang tep {tep.suffix!r}: {tep}"
            )

    return bo_nap.nap(tep)