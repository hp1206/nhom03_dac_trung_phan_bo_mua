import csv
import pandas as pd
import xarray as xr

from pathlib import Path
from .lop_co_so import BoNapDuLieu, LoiDuLieu
from .cau_hinh import CauHinh

class BoNapGeoNames(BoNapDuLieu):
    """Bo nap du lieu GeoNames tu tep TXT."""
    def __init__(self, cau_hinh: CauHinh):
        super().__init__("GeoNames")
        self._quy_tac = cau_hinh.nap.geonames

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.

        Ngoai le:
            LoiDuLieu: khi tep khong doc duoc hoac rong.
        """

        path = self.kiem_tra_tep(duong_dan)
        ten_cot = self._quy_tac.danh_sach_cot

        try:
            df = pd.read_csv(
                path,
                sep="\t",
                header=None,
                names=ten_cot,
                dtype=str,
                keep_default_na=False,
                quoting=csv.QUOTE_NONE,
                encoding="utf-8"
            )
        except (OSError, UnicodeDecodeError, pd.errors.ParserError) as e:
            raise LoiDuLieu(f"Khong the doc tep Geonames: {e}") from e

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)

        return df

class BoNapDuLieuERA5(BoNapDuLieu):
    """Bo nap du lieu cho du lieu ERA5."""

    def __init__(self, cau_hinh: CauHinh):
        super().__init__("ERA5")
        self._quy_tac = cau_hinh.nap.era5

    def nap(self, duong_dan: str | Path | list[str | Path]) -> pd.DataFrame:
        """Doc du lieu tho tu mot hoac nhieu tep .nc va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: Duong dan toi tep du lieu tho hoac danh sach cac tep .nc.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.
        """
        if isinstance(duong_dan, (list, tuple)):
            if not duong_dan:
                raise LoiDuLieu("Danh sach duong dan tep ERA5 khong duoc rong.")
            cac_tep = [self.kiem_tra_tep(p) for p in duong_dan]
        else:
            cac_tep = [self.kiem_tra_tep(duong_dan)]

        danh_sach_df: list[pd.DataFrame] = []

        try:
            for tep in cac_tep:
                with xr.open_dataset(tep, engine="h5netcdf") as ds:
                    danh_sach_df.append(ds.to_dataframe().reset_index())

            df = (
                pd.concat(danh_sach_df, ignore_index=True)
                if len(danh_sach_df) > 1
                else danh_sach_df[0]
            )
        except Exception as e:
            raise LoiDuLieu(
                f"Khong the doc tep ERA5: {e}"
            ) from e

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)

        return df