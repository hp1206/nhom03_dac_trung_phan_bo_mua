import logging
import pandas as pd
import geopandas as gpd
import numpy as np

from pathlib import Path
from .lop_co_so import LoiDuLieu, LoiThieuCot
from .cau_hinh import CauHinh


logger = logging.getLogger(__name__)



class BoLamSachGeoNames:
    """Lop thuc hien lam sach du lieu theo tham so tu cau_hinh.yaml."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """
        Khoi tao bo lam sach voi tu dien cau hinh.

        Tham so:
            cau_hinh: doi tuong CauHinh da duoc kiem tra.
        """
        self._quy_tac = cau_hinh.lam_sach.geonames


    @property
    def buoc_luoi(self) -> float:
        """Tra ve buoc luoi (do) cua du lieu ERA5."""
        return self._quy_tac.buoc_luoi


    def _ghi_buoc(self, buoc: str, truoc: int, sau: int, ly_do: str) -> None:
        """Ghi nhat ky so dong vao, ra, bi loai cua mot buoc."""
        logger.info(
            "lam_sach | %s: vao=%d ra=%d loai=%d | ly do: %s",
            buoc, truoc, sau, truoc - sau, ly_do,
        )



    def loc_dia_danh(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi giu dia danh co cu dan sinh song (feature_class la A va P).

        Tham so:
            df: bang GeoNames.

        Tra ve:
            Bang chi gom cac dia danh thuoc ma_quoc_gia va ma_phan_loai_can_dung.
        """
        dieu_kien = (df["country_code"].eq(self._quy_tac.ma_quoc_gia) 
                    & df["feature_class"].isin(self._quy_tac.ma_phan_loai_can_dung))

        return df.loc[dieu_kien].copy()


    def xoa_dia_danh_lich_su(self, df: pd.DataFrame,) -> pd.DataFrame:
        """Loai bo dia danh co feature code thuoc danh sach ma lich su.

        Tham so:
            df: bang dia danh da loc.

        Tra ve:
            Bang da loai bo dia danh co ma_lich_su.
        """
        return df.loc[~df["feature_code"].isin(self._quy_tac.ma_lich_su)].copy()


    def chuan_hoa_toa_do(self, df: pd.DataFrame) -> pd.DataFrame:
        """Them latitude_grid, longitude_grid la toa do o luoi gan toa do goc nhat, giu toa do goc.

        Tham so:
            df: bang dia danh co latitude va longitude.

        Tra ve:
            Bang moi co them latitude_grid va longitude_grid.
        """
        df = df.copy()
        buoc = self.buoc_luoi

        for goc, moi in (("latitude", "latitude_grid"), ("longitude", "longitude_grid")):
            x = pd.to_numeric(df[goc], errors = "coerce")
            df[moi] = (np.floor(x / buoc + 0.5) * buoc).round(2)

        return df


    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien toan bo quy trinh lam sach GeoNames.

        Tham so:
            df: bang GeoNames tho.

        Tra ve:
            Bang GeoNames da loc va chuan hoa toa do.
        """
        df = df.copy()

        df = self.loc_dia_danh(df)
        df = self.xoa_dia_danh_lich_su(df)
        df = self.chuan_hoa_toa_do(df)

        return df.reset_index(drop=True)
    
    
def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """
    Lam sach bang du lieu theo cau hinh mac dinh.

    Tham so:
        df: Bang du lieu tho can lam sach.

    Tra ve:
        Bang du lieu da duoc lam sach.

    Ngoai le:
        DuLieuRongError: Khi bang rong hoac cot bat buoc toan gia tri thieu.
        ThieuCotError: Khi thieu cot bat buoc trong cau_hinh.yaml.
    """
    return BoLamSachGeoNames(CauHinh.tu_yaml).thuc_hien(df)

