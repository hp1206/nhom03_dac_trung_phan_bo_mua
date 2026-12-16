import logging
import pandas as pd
import geopandas as gpd
import numpy as np

from pathlib import Path
from .cau_hinh import CauHinh
from .lop_co_so import LoiDuLieu, LoiThieuCot


logger = logging.getLogger(__name__)


class BoLamSachGeoNames:
    """Lop thuc hien lam sach du lieu theo tham so tu cau_hinh.yaml."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bo lam sach voi tu dien cau hinh.

        Tham so:
            cau_hinh: doi tuong CauHinh da duoc kiem tra.
        """
        self._cau_hinh = cau_hinh
        self._quy_tac = cau_hinh.lam_sach.geonames
        self._ghi_log_buoc = True


    @property
    def buoc_luoi(self) -> float:
        """Tra ve buoc luoi (do) cua du lieu ERA5."""
        return self._quy_tac.buoc_luoi


    @property
    def cot_can_dung(self) -> list:
        nap = self._cau_hinh.nap.geonames
        return list(nap.cot_su_dung) or list(nap.danh_sach_cot)


    def _ghi_buoc(self, buoc: str, truoc: int, sau: int) -> None:
        """Ghi nhat ky so dong vao, ra, bi loai cua mot buoc."""
        if not self._ghi_log_buoc:
            return
        
        logger.info(
            "lam_sach | %s: vao=%d ra=%d loai=%d",
            buoc, truoc, sau, truoc - sau
        )


    def loc_cot(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi giu cac cot can dung theo cau hinh.

        Tham so:
            df: bang GeoNames.

        Tra ve:
            Bang moi chi gom cot trong cot_su_dung theo thu tu cau hinh.
        """
        ket_qua = df.loc[:, list(self.cot_can_dung)].copy()
        self._ghi_buoc("buoc_loc_cot", len(df), len(ket_qua))
        return ket_qua

    def loc_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xoa di nhung dong co gia tri rong trong cac cot can dung.
        
        Tham so:
            df: bang GeoNames.
            
        Tra ve:
            Bang GeoNames sau khi da xoa nhung dong co gia tri rong."""
        df = df[self.cot_can_dung].copy()
        dieu_kien = (df.isna() | df.astype("string").apply(lambda cot : cot.str.strip().eq(""))).any(axis = 1)
        ket_qua = df.loc[~dieu_kien].copy()

        self._ghi_buoc("buoc_loc_gia_tri_thieu", len(df), len(ket_qua))
        return ket_qua


    def chuan_hoa_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa kieu du lieu toa do sang dang so thuc.
        
        Tham so:
            df: bang GeoNames.
        
        Tra ve:
            bang GeoNames voi toa do kieu du lieu so thuc.
        """
        ket_qua = df.copy()
        ket_qua["latitude"] = pd.to_numeric(df["latitude"], errors="coerce").astype("Float64")
        ket_qua["longitude"] = pd.to_numeric(df["longitude"], errors="coerce").astype("Float64")
        self._ghi_buoc("buoc_chuan_hoa_kieu", len(df), len(ket_qua))
        return ket_qua


    def loc_dia_danh(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi giu dia danh co cu dan sinh song (feature_class la A va P).

        Tham so:
            df: bang GeoNames.

        Tra ve:
            Bang chi gom cac dia danh thuoc ma_quoc_gia va ma_phan_loai_can_dung.
        """
        dieu_kien = (df["country_code"].eq(self._quy_tac.ma_quoc_gia) 
                    & df["feature_class"].isin(self._quy_tac.ma_phan_loai_can_dung))
        ket_qua = df.loc[dieu_kien].copy()
        self._ghi_buoc("buoc_loc_dia_danh", len(df), len(ket_qua))

        return ket_qua


    def xoa_dia_danh_lich_su(self, df: pd.DataFrame,) -> pd.DataFrame:
        """Loai bo dia danh co feature code thuoc danh sach ma lich su.

        Tham so:
            df: bang dia danh da loc.

        Tra ve:
            Bang da loai bo dia danh co ma_lich_su.
        """
        ket_qua = df.loc[~df["feature_code"].isin(list(self._quy_tac.ma_lich_su))].copy()
        self._ghi_buoc("buoc_xoa_lich_su", len(df), len(ket_qua))
        return ket_qua


    def chuan_hoa_toa_do(self, df: pd.DataFrame) -> pd.DataFrame:
        """Them latitude_grid, longitude_grid la toa do o luoi gan toa do goc nhat, giu toa do goc.

        Tham so:
            df: bang dia danh co latitude va longitude.

        Tra ve:
            Bang moi co them latitude_grid va longitude_grid.
        """
        ket_qua = df.copy()
        buoc = self.buoc_luoi

        for goc, moi in (("latitude", "latitude_grid"), ("longitude", "longitude_grid")):
            ket_qua[moi] = (np.floor(ket_qua[goc] / buoc + 0.5) * buoc).round(2)

        self._ghi_buoc("buoc_chuan_hoa_toa_do", len(df), len(ket_qua))
        return ket_qua


    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien toan bo quy trinh lam sach GeoNames.

        Tham so:
            df: bang GeoNames tho.

        Tra ve:
            Bang GeoNames da loc va chuan hoa toa do.
        """
        df = df.copy()
        df = self.loc_cot(df)
        df = self.loc_gia_tri_thieu(df)
        df = self.chuan_hoa_kieu(df)
        df = self.loc_dia_danh(df)
        df = self.xoa_dia_danh_lich_su(df)
        df = self.chuan_hoa_toa_do(df)

        return df.reset_index(drop=True)

    def tinh_thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        pass


class BoLamSachERA5:
    """Lop thuc hien lam sach du lieu ERA5 theo tham so tu CauHinh."""

    _KHOA_CHINH = ["valid_time", "latitude", "longitude"]
    _NGUONG_AM_NHO = -1e-3

    def __init__(self, cau_hinh: CauHinh) -> None:
        """
        Khoi tao bo lam sach voi doi tuong cau hinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh da duoc nap va kiem tra hop le.
        """
        self._cau_hinh = cau_hinh
        self._quy_tac = cau_hinh.lam_sach.era5
        self._ghi_log_buoc = True

    def _ghi_buoc(self, buoc: str, truoc: int, sau: int) -> None:
        """Ghi nhat ky so dong vao, ra, bi loai cua mot buoc (co the tat tam thoi)."""
        if not self._ghi_log_buoc:
            return
        logger.info(
            "lam_sach | %s: vao=%d ra=%d loai=%d",
            buoc, truoc, sau, truoc - sau,
        )

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """
        Kiem tra tinh hop le cua bang du lieu truoc khi lam sach.

        Tham so:
            df: Bang du lieu can kiem tra.

        Ngoai le:
            LoiDuLieu: Khi df rong hoac co cot bat buoc toan gia tri thieu.
            LoiThieuCot: Khi df thieu mot hoac nhieu cot bat buoc.
        """
        if df.empty:
            raise LoiDuLieu("Bang du lieu dau vao rong.")

        cot_bat_buoc = list(
            dict.fromkeys(
                [*self._cau_hinh.nap.era5.cot_su_dung, *self._KHOA_CHINH, "tp"]
            )
        )
        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]

        if cot_thieu:
            raise LoiThieuCot(f"Thieu cac cot bat buoc: {cot_thieu}")

        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise LoiDuLieu(f"Cot '{cot}' toan gia tri thieu.")

    def _hop_nhat_expver(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 1: Uu tien expver='0001' co du lieu tp va xoa cot phu (number, expver)."""
        truoc = len(df)
        ket_qua = df

        if "expver" in ket_qua.columns and "tp" in ket_qua.columns:
            ket_qua = (
                ket_qua.assign(_tp_na=ket_qua["tp"].isna())
                .sort_values(["_tp_na", "expver"])
                .drop_duplicates(subset=self._KHOA_CHINH, keep="first")
                .drop(columns=["_tp_na"])
            )

        ket_qua = ket_qua.drop(columns=["number", "expver"], errors="ignore")
        self._ghi_buoc(buoc="buoc_1_hop_nhat_expver", truoc=truoc, sau=len(ket_qua))
        return ket_qua

    def _chuan_hoa_kieu_va_thoi_gian(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 2: Chuan hoa kieu du lieu va chuyen valid_time sang mui gio dia phuong."""
        truoc = len(df)
        mui_gio = self._quy_tac.mui_gio_bu

        df["valid_time"] = (
            pd.to_datetime(df["valid_time"], errors="coerce")
            + pd.Timedelta(hours=mui_gio)
        )
        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce").astype("Float64")
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce").astype("Float64")

        self._ghi_buoc(buoc="buoc_2_chuan_hoa_kieu", truoc=truoc, sau=len(df))
        return df

    def _quy_doi_don_vi_va_khu_nhieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 3: Doi don vi tp sang mm va khu nhieu so hoc am gan 0."""
        truoc = len(df)
        he_so_doi = self._quy_tac.he_so_doi_don_vi

        df["tp"] = pd.to_numeric(df["tp"], errors="coerce").astype("Float64") * he_so_doi
        df.loc[(df["tp"] < 0) & (df["tp"] > self._NGUONG_AM_NHO), "tp"] = 0.0

        self._ghi_buoc(buoc="buoc_3_quy_doi_tp", truoc=truoc, sau=len(df))
        return df

    def _loai_ban_ghi_trung_va_loi_khoa(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 4: Xoa dong loi ep kieu khoa chinh (4a) va loai ban ghi trung lap (4b)."""
        truoc_loi_khoa = len(df)
        ket_qua = df.dropna(subset=self._KHOA_CHINH)
        self._ghi_buoc(
            buoc="buoc_4a_loai_loi_khoa_chinh",
            truoc=truoc_loi_khoa,
            sau=len(ket_qua),
        )

        truoc_trung = len(ket_qua)
        ket_qua = ket_qua.drop_duplicates(subset=self._KHOA_CHINH, keep="first")
        self._ghi_buoc(
            buoc="buoc_4b_loai_trung_lap",
            truoc=truoc_trung,
            sau=len(ket_qua),
        )
        return ket_qua

    def _xu_ly_thieu_va_loc_nguong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Buoc 5: Loai dong thieu tp (5a) va loc theo nguong hop le trong cau hinh (5b, 5c)."""
        truoc_thieu = len(df)
        ket_qua = df.dropna(subset=["tp"])
        self._ghi_buoc(
            buoc="buoc_5a_loai_thieu_tp",
            truoc=truoc_thieu,
            sau=len(ket_qua),
        )

        tp_min = self._quy_tac.gia_tri_toi_thieu
        tp_max = self._quy_tac.gia_tri_toi_da

        truoc_min = len(ket_qua)
        ket_qua = ket_qua[ket_qua["tp"] >= tp_min]
        self._ghi_buoc(
            buoc="buoc_5b_loc_tp_min",
            truoc=truoc_min,
            sau=len(ket_qua),
        )

        truoc_max = len(ket_qua)
        ket_qua = ket_qua[ket_qua["tp"] <= tp_max]
        self._ghi_buoc(
            buoc="buoc_5c_loc_tp_max",
            truoc=truoc_max,
            sau=len(ket_qua),
        )

        return ket_qua

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Thuc hien quy trinh lam sach tren ban sao cua df va xuat thong ke ra log.

        Tham so:
            df: Bang du lieu goc (khong bi thay doi).

        Tra ve:
            Bang du lieu moi da duoc lam sach.
        """
        self.kiem_tra_dau_vao(df)

        ban_sao = df.copy()

        ban_sao = self._hop_nhat_expver(ban_sao)
        ban_sao = self._chuan_hoa_kieu_va_thoi_gian(ban_sao)
        ban_sao = self._quy_doi_don_vi_va_khu_nhieu(ban_sao)
        ban_sao = self._loai_ban_ghi_trung_va_loi_khoa(ban_sao)
        ban_sao = self._xu_ly_thieu_va_loc_nguong(ban_sao)

        return ban_sao.reset_index(drop=True)

    def tinh_thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """
        Chay lai tung buoc lam sach theo dung thu tu cua thuc_hien tren ban sao
        cua 'truoc', do so dong bi loai o moi buoc de tinh 4 chi so thong ke va ghi log.
        Nhat ky tung buoc bi tat trong luc chay de khong lap voi log cua thuc_hien.

        Tham so:
            truoc: Bang du lieu truoc khi lam sach.
            sau: Bang du lieu sau khi lam sach (hien chua duoc su dung, giu lai
                de tuong thich chu ky ham).

        Tra ve:
            Tu dien gom 4 khoa:
            - gia_tri_thieu: dong co tp thieu san (NaN/None truoc khi ep kieu), bi loai o buoc 5a.
            - ban_ghi_trung: dong trung khoa chinh bi loai o buoc 4b.
            - kieu_sai: dong loi ep kieu o khoa chinh (buoc 4a) va o tp (buoc 5a).
            - danh_muc_chuan_hoa: luon bang 0 (ERA5 toan du lieu so).
        """
        self.kiem_tra_dau_vao(truoc)

        self._ghi_log_buoc = False
        try:
            # Buoc 1: Hop nhat expver
            df_buoc = self._hop_nhat_expver(truoc.copy())

            # Danh dau tp thieu san truoc khi ep kieu de phan biet voi loi ep kieu
            df_buoc = df_buoc.assign(_tp_thieu_goc=df_buoc["tp"].isna())

            # Buoc 2 & 3: Chuan hoa kieu, doi don vi
            df_buoc = self._chuan_hoa_kieu_va_thoi_gian(df_buoc)
            df_buoc = self._quy_doi_don_vi_va_khu_nhieu(df_buoc)
        finally:
            self._ghi_log_buoc = True

        # Buoc 4a: Loai dong loi khoa chinh (do ep kieu)
        # Viet thang thao tac vi _loai_ban_ghi_trung_va_loi_khoa khong tra so lieu rieng 4a/4b
        so_dong_truoc_khoa = len(df_buoc)
        df_buoc = df_buoc.dropna(subset=self._KHOA_CHINH)
        kieu_sai_khoa = so_dong_truoc_khoa - len(df_buoc)

        # Buoc 4b: Loai ban ghi trung
        so_dong_truoc_trung = len(df_buoc)
        df_buoc = df_buoc.drop_duplicates(subset=self._KHOA_CHINH, keep="first")
        ban_ghi_trung = so_dong_truoc_trung - len(df_buoc)

        # Buoc 5a: Tach tp thieu thanh thieu san va loi ep kieu
        tp_na = df_buoc["tp"].isna()
        thieu_goc = df_buoc["_tp_thieu_goc"].astype(bool)
        gia_tri_thieu = int((tp_na & thieu_goc).sum())
        kieu_sai_tp = int((tp_na & ~thieu_goc).sum())

        kieu_sai = kieu_sai_khoa + kieu_sai_tp

        # ERA5 toan du lieu so, khong co cot danh muc can chuan hoa
        danh_muc_chuan_hoa = 0

        ket_qua = {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }

        logger.info(
            "lam_sach | thong_ke: gia_tri_thieu=%d ban_ghi_trung=%d kieu_sai=%d danh_muc_chuan_hoa=%d",
            ket_qua["gia_tri_thieu"],
            ket_qua["ban_ghi_trung"],
            ket_qua["kieu_sai"],
            ket_qua["danh_muc_chuan_hoa"],
        )

        return ket_qua

def _chon_bo_lam_sach(df: pd.DataFrame, cau_hinh: CauHinh) -> BoLamSachERA5 | BoLamSachGeoNames:
    """Chon bo lam sach theo nguon: bang co cot valid_time la ERA5, con lai la GeoNames."""

    if "valid_time" in df.columns:
        return BoLamSachERA5(cau_hinh)
    return BoLamSachGeoNames(cau_hinh)


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """
    Lam sach bang du lieu theo cau hinh mac dinh.

    Tham so:
        df: Bang du lieu tho can lam sach.

    Tra ve:
        Bang du lieu da duoc lam sach.   
    """
    return _chon_bo_lam_sach(df, CauHinh.tu_yaml()).thuc_hien(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke ket qua lam sach giua bang truoc va bang sau.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
    """
    return _chon_bo_lam_sach(truoc, CauHinh.tu_yaml()).tinh_thong_ke(truoc, sau)