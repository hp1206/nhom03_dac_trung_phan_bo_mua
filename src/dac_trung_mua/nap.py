import csv
import pandas as pd

from pathlib import Path
from .lop_co_so import BoNapDuLieu, LoiDuLieu
from .cau_hinh import DOC

class BoNapGeoNames(BoNapDuLieu):
    """Bo nap du lieu GeoNames tu tep TXT."""
    def __init__(self):
        super().__init__("GeoNames")

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.

        Ngoai le:
            LoiDuLieuError: khi tep khong doc duoc hoac rong.
        """

        path = self.kiem_tra_tep(duong_dan)
        ten_cot = DOC["danh_sach_cot"]["geonames"]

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

        self.kiem_tra_cot(df, ten_cot)

        return df
        