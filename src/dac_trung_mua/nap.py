import pandas as pd
import xarray as xr

from pathlib import Path
from .lop_co_so import BoNapDuLieu, LoiDuLieu
from .cau_hinh import DOC


class BoNapDuLieuERA5(BoNapDuLieu):
    """Bo nap du lieu cho du lieu ERA5."""

    def __init__(self):
        super().__init__("ERA5")

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: Duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.
        """

        path = self.kiem_tra_tep(duong_dan)
        ten_cot = DOC["danh_sach_cot"]["era5"]

        try:
            with xr.open_dataset(path, engine="cfgrib") as ds:
                df = ds.to_dataframe().reset_index()

        except Exception as e:
            raise LoiDuLieu(
                f"Khong the doc tep ERA5: {e}"
            ) from e

        self.kiem_tra_cot(df, ten_cot)

        return df
