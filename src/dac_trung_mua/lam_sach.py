import logging
import pandas as pd
import geopandas as gpd
import numpy as np

from pathlib import Path
from .lop_co_so import LoiDuLieu, LoiThieuCot
from .cau_hinh import DOC


logger = logging.getLogger(__name__)


def tao_polygon_mien(duong_dan_tho: str | Path, tinh_sang_vung: dict[str, str]) -> gpd.GeoDataFrame:
    """Tao polygon cho 3 mien Bac, Trung, Nam tu polygon cua cac tinh thanh.
    
    Tham so: 
        duong dan toi tep polygon cac tinh thanh.
    
    Tra ve: 
        polygon cua 3 mien.
    
    Ngoai le:
        LoiDuLieu: khi tep khong ton tai hoac khong phai la tep.
        LoiDuLieu: khi tep rong.
    """

    duong_dan = Path(duong_dan_tho)
    if not duong_dan.exists() or not duong_dan.is_file():
        raise LoiDuLieu(f"Khong tim thay tep du lieu: {duong_dan}")

    gdf = gpd.read_file(duong_dan)
    if gdf.empty:
        raise LoiDuLieu("Du lieu Polygon tinh rong.")

    gdf = gdf.copy()

    # Gán miền cho từng tỉnh/thành và khu vực đảo
    gdf["region"] = gdf["adm1_name"].map(tinh_sang_vung)

    # Kiểm tra các đối tượng chưa được ánh xạ
    thieu = gdf[gdf["region"].isna()]["adm1_name"].tolist()

    if thieu:
        raise LoiDuLieu(f"Du lieu tinh sang vung rong hoac chua chinh xac: {thieu}")

    # Gộp các Polygon theo miền
    regions = gdf.dissolve(
        by="region",
        as_index=False
    )

    return regions

class BoLamSachGeoNames:
    """Lop thuc hien lam sach du lieu theo tham so tu cau_hinh.yaml."""

    def __init__(self, cau_hinh: dict[str, object]) -> None:
        """
        Khoi tao bo lam sach voi tu dien cau hinh.

        Tham so:
            cau_hinh: Tu dien chua tham so doc tu cau_hinh.yaml.
        """
        self._cau_hinh = cau_hinh
        self._quy_tac = cau_hinh["lam_sach"]["geonames"]
        self._duong_dan_tinh = Path(cau_hinh["duong_dan"]["ranh_gioi_hanh_chinh_cap_tinh"])


    @property
    def do_phan_giai(self) -> float:
        """Tra ve do phan giai cua luoi ERA5."""
        return float(self._quy_tac["do_phan_giai"])


    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang va cac cot bat buoc.

        Tham so:
            df: bang GeoNames can kiem tra.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot toan gia tri thieu.
            LoiThieuCot: khi thieu cot bat buoc.
        """

        if df.empty:
            raise LoiDuLieu("Bang GeoNames dau vao rong.")

        cot_bat_buoc = self._cau_hinh["du_lieu"]["cot_bat_buoc"]
        cot_thieu = [cot for cot in cot_bat_buoc if cot not in df.columns]

        if cot_thieu:
            raise LoiThieuCot(
                f"Thieu cac cot bat buoc: {', '.join(cot_thieu)}"
            )


    def loc_dia_danh(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi giu dia danh co cu dan sinh song (feature_class la A va P).

        Tham so:
            df: bang GeoNames.

        Tra ve:
            Bang chi gom cac dia danh thuoc nhom duoc giu.
        """
        danh_sach = self._quy_tac["feature_class"]
        return df.loc[df["feature_class"].isin(danh_sach)].copy()


    def xoa_dia_danh_lich_su(self, df: pd.DataFrame,) -> pd.DataFrame:
        """Loai bo dia danh co feature_code ket thuc bang H.

        Tham so:
            df: bang dia danh da loc.

        Tra ve:
            Bang da loai bo dia danh lich su.
        """
        return df.loc[~df["feature_code"].str.endswith("H", na=False)].copy()


    def chuan_hoa_toa_do(self, df: pd.DataFrame) -> pd.DataFrame:
        """Anh xa toa do dia danh vao diem luoi ERA5 gan nhat.

        Tham so:
            df: bang dia danh co latitude va longitude.

        Tra ve:
            Bang moi co them latitude_grid va longitude_grid.
        """
        df = df.copy()
        buoc = self.do_phan_giai

        for goc, moi in (("latitude", "latitude_grid"), ("longitude", "longitude_grid")):
            x = pd.to_numeric(df[goc], errors = "coerce")
            df[moi] = (np.floor(x / buoc + 0.5) * buoc).round(2)

        return df


    def gan_vung(self, df:pd.DataFrame) -> pd.DataFrame:
        """Them cot mien cho moi dia danh trong bo du lieu.
        
        Tham so: 
            df: bang GeoNames sau khi xu li.
        
        Tra ve:
            Bang GeoNames sau khi them cot mien.
        """
        df = df.copy()

        vung = tao_polygon_mien(self._duong_dan_tinh, self._quy_tac["tinh_sang_vung"])

        lat = pd.to_numeric(df["latitude"], errors = "coerce")
        lon = pd.to_numeric(df["longitude"], errors = "coerce")

        hop_le = (lat.between(-90, 90) & lon.between(-180, 180))

        diem = gpd.GeoDataFrame(
            {"id": df.index[hop_le]},
            geometry=gpd.points_from_xy(
            lon[hop_le], lat[hop_le],
            ),
            crs="EPSG:4326"
        )

        if diem.empty:
            df["region"] = "Ngoai Viet Nam"
            return df

        vung = vung.to_crs(diem.crs)
        noi = gpd.sjoin(
            diem,
            vung[["region", "geometry"]],
            how="left",
            predicate="covered_by"
            )

        cot_mien = (
            noi.drop_duplicates("id")
            .dropna(subset = "region")
            .set_index("id")["region"]
        )

        df["region"] = "Ngoai Viet Nam"
        df.loc[cot_mien.index, "region"] = cot_mien      

        return df   

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien toan bo quy trinh lam sach GeoNames.

        Tham so:
            df: bang GeoNames tho.

        Tra ve:
            Bang GeoNames da loc va chuan hoa toa do.
        """
        df = df.copy()
        """self.kiem_tra_dau_vao(df)"""
        dong_dau_vao = len(df)

        df = self.loc_dia_danh(df)
        df = self.xoa_dia_danh_lich_su(df)
        df = self.gan_vung(df)
        df = self.chuan_hoa_toa_do(df)

        logger.info(
            "Lam sach GeoNames: %d dong dau vao, %d dong dau ra.",
            dong_dau_vao, len(df)
        )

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
    cau_hinh = DOC
    bo_lam_sach = BoLamSachGeoNames(cau_hinh)

    return bo_lam_sach.thuc_hien(df)

