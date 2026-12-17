"""Lam sach du lieu ERA5, GeoNames va thong ke khuyet tat theo cau hinh."""

from collections.abc import Callable
import functools
import logging
import re

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh, LamSachERA5, LamSachGeoNames
from .lop_co_so import BoLamSach, LoiDuLieu, LoiThieuCot

logger = logging.getLogger(__name__)


def ghi_log_buoc(ten_buoc: str, ly_do: str) -> Callable:
    """Bo trang tri ghi nhat ky so dong vao/ra/bi loai va ly do cho moi buoc.

    Tham so:
        ten_buoc: ten ngan gon cua buoc lam sach.
        ly_do: ly do loc hoac bien doi du lieu o buoc nay.

    Tra ve:
        Ham trang tri boc phuong thuc nhan (self, df, ...).

    Ngoai le:
        Khong co.
    """
    def trang_tri(f: Callable) -> Callable:
        @functools.wraps(f)
        def boc(self: BoLamSach, df: pd.DataFrame, *args, **kwargs) -> pd.DataFrame:
            vao = len(df)
            ket_qua = f(self, df, *args, **kwargs)
            if getattr(self, "_ghi_log_buoc", True):
                ra = len(ket_qua)
                logger.info(
                    "%s | %s: vao=%d ra=%d loai=%d | ly_do=%s",
                    self.ten_nguon,
                    ten_buoc,
                    vao,
                    ra,
                    vao - ra,
                    ly_do,
                )
            return ket_qua

        return boc

    return trang_tri


class BoLamSachERA5(BoLamSach):
    """Bo lam sach bang luong mua ERA5 theo gio tren luoi toa do."""

    _KHOA_CHINH: tuple[str, ...] = ("valid_time", "latitude", "longitude")

    def __init__(
        self,
        quy_tac: LamSachERA5,
        cot_su_dung: tuple[str, ...],
    ) -> None:
        """Khoi tao bo lam sach ERA5 voi quy tac va danh sach cot tu cau_hinh.yaml.

        Tham so:
            quy_tac: doi tuong LamSachERA5 chua nguong, don vi va mui gio.
            cot_su_dung: danh sach cot su dung cua nguon ERA5.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieu: khi ten nguon hoac danh sach cot_su_dung rong.
        """
        super().__init__("ERA5")
        if not cot_su_dung:
            raise LoiDuLieu("Danh sach cot_su_dung cua ERA5 khong duoc rong.")
        self._quy_tac = quy_tac
        self._cot_su_dung = tuple(cot_su_dung)

    @property
    def cot_su_dung(self) -> tuple[str, ...]:
        """Tra ve cac cot su dung cua bang ERA5.

        Tham so:
            Khong co.

        Tra ve:
            Tuple ten cac cot su dung.

        Ngoai le:
            Khong co.
        """
        return self._cot_su_dung

    def _mat_na_expver_chinh_thuc(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve mat na cac dong thuoc ban ERA5 chinh thuc theo expver."""
        if "expver" not in df.columns:
            return pd.Series(True, index=df.index)
        ma_chuan = set(self._quy_tac.ma_expver_chinh_thuc)
        return df["expver"].astype("string").str.strip().isin(ma_chuan)

    @ghi_log_buoc("loc_expver_chinh_thuc", "chi giu ban ERA5 chinh thuc, bo ERA5T")
    def _loc_expver_chinh_thuc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chi giu ban ghi co ma expver chinh thuc va bo cot phu number, expver."""
        ket_qua = df.loc[self._mat_na_expver_chinh_thuc(df)]
        return ket_qua.drop(columns=["expver"], errors="ignore")

    @ghi_log_buoc("ep_kieu", "chuyen valid_time sang datetime va toa do, tp sang so")
    def _ep_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu cac cot thoi gian, toa do va luong mua voi errors='coerce'."""
        return df.assign(
            valid_time=pd.to_datetime(df["valid_time"], errors="coerce"),
            latitude=pd.to_numeric(df["latitude"], errors="coerce"),
            longitude=pd.to_numeric(df["longitude"], errors="coerce"),
            tp=pd.to_numeric(df["tp"], errors="coerce"),
        )

    @ghi_log_buoc("loai_khoa_sai_kieu", "bo dong thieu hoac loi ep kieu o khoa chinh")
    def _loai_khoa_sai_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo cac dong co khoa chinh (valid_time, latitude, longitude) bi NaN/NaT."""
        return df.dropna(subset=list(self._KHOA_CHINH))

    @ghi_log_buoc("doi_mui_gio", "chuyen valid_time tu UTC sang mui gio dia phuong")
    def _doi_mui_gio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Cong bu mui gio theo cau hinh cho cot valid_time."""
        bu = pd.Timedelta(hours=self._quy_tac.mui_gio_bu)
        return df.assign(valid_time=df["valid_time"] + bu)

    @ghi_log_buoc("doi_don_vi_tp", "doi tp tu m sang mm va khu nhieu am gan 0")
    def _doi_don_vi_tp(self, df: pd.DataFrame) -> pd.DataFrame:
        """Quy doi tp sang mm va dua nhieu so hoc am trong [nguong_am_nho, 0) ve 0."""
        tp_mm = df["tp"] * self._quy_tac.he_so_doi_don_vi
        nhieu_am = (tp_mm < 0) & (tp_mm >= self._quy_tac.nguong_am_nho)
        return df.assign(tp=tp_mm.where(~nhieu_am, 0.0))

    @ghi_log_buoc("danh_dau_tp_ngoai_nguong", "coi tp ngoai khoang vat ly la thieu")
    def _danh_dau_tp_ngoai_nguong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyen gia tri tp nam ngoai [gia_tri_toi_thieu, gia_tri_toi_da] thanh NaN."""
        tp_min = self._quy_tac.gia_tri_toi_thieu
        tp_max = self._quy_tac.gia_tri_toi_da
        return df.assign(tp=df["tp"].where(df["tp"].between(tp_min, tp_max)))

    @ghi_log_buoc("loai_tp_thieu", "bo dong thieu tp hoac tp ngoai nguong vat ly")
    def _loai_tp_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai bo cac dong co tp la NaN."""
        return df.dropna(subset=["tp"])

    @ghi_log_buoc("loai_ban_ghi_trung", "giu 1 ban ghi duy nhat cho moi khoa chinh")
    def _loai_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo cac ban ghi trung theo khoa (valid_time, latitude, longitude)."""
        return df.drop_duplicates(subset=list(self._KHOA_CHINH), keep="first")

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien tron ven quy trinh lam sach ERA5 ma khong sua df goc.

        Tham so:
            df: bang du lieu ERA5 tho dau vao.

        Tra ve:
            Bang du lieu ERA5 sach gom 4 cot valid_time, latitude, longitude, tp.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac co cot su dung toan gia tri thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(df)
        ket_qua = self._loc_expver_chinh_thuc(df)
        ket_qua = self._ep_kieu(ket_qua)
        ket_qua = self._loai_khoa_sai_kieu(ket_qua)
        ket_qua = self._doi_mui_gio(ket_qua)
        ket_qua = self._doi_don_vi_tp(ket_qua)
        ket_qua = self._danh_dau_tp_ngoai_nguong(ket_qua)
        ket_qua = self._loai_tp_thieu(ket_qua)
        ket_qua = self._loai_ban_ghi_trung(ket_qua)
        cot_ra = [*self._KHOA_CHINH, "tp"]
        return ket_qua[cot_ra].reset_index(drop=True)

    def _phan_loai_dong_tho(
        self, truoc: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
        """Tach cac mat na kieu_sai va gia_tri_thieu (loai tru nhau) tren ban chinh thuc."""
        self.kiem_tra_dau_vao(truoc)
        goc = truoc.loc[self._mat_na_expver_chinh_thuc(truoc)]

        vt = pd.to_datetime(goc["valid_time"], errors="coerce")
        lat = pd.to_numeric(goc["latitude"], errors="coerce")
        lon = pd.to_numeric(goc["longitude"], errors="coerce")
        tp = pd.to_numeric(goc["tp"], errors="coerce")

        kieu_sai = (
            (vt.isna() & goc["valid_time"].notna())
            | (lat.isna() & goc["latitude"].notna())
            | (lon.isna() & goc["longitude"].notna())
            | (tp.isna() & goc["tp"].notna())
        )

        tp_mm = tp * self._quy_tac.he_so_doi_don_vi
        nhieu_am = (tp_mm < 0) & (tp_mm >= self._quy_tac.nguong_am_nho)
        tp_mm = tp_mm.where(~nhieu_am, 0.0)
        ngoai_nguong = tp_mm.notna() & ~tp_mm.between(
            self._quy_tac.gia_tri_toi_thieu,
            self._quy_tac.gia_tri_toi_da,
        )
        khoa_thieu_goc = (
            goc["valid_time"].isna()
            | goc["latitude"].isna()
            | goc["longitude"].isna()
        )
        gia_tri_thieu = ~kieu_sai & (khoa_thieu_goc | goc["tp"].isna() | ngoai_nguong)

        hop_le = pd.DataFrame(
            {"valid_time": vt, "latitude": lat, "longitude": lon},
            index=goc.index,
        ).loc[~kieu_sai & ~gia_tri_thieu]
        return hop_le, kieu_sai, gia_tri_thieu

    def dem_gia_tri_thieu(self, truoc: pd.DataFrame) -> int:
        """Dem so dong ERA5 chinh thuc co gia tri thieu goc hoac tp ngoai nguong.

        Tham so:
            truoc: bang du lieu ERA5 tho.

        Tra ve:
            So nguyen luong dong thieu gia tri can xu ly.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        _, _, gia_tri_thieu = self._phan_loai_dong_tho(truoc)
        return int(gia_tri_thieu.sum())

    def dem_ban_ghi_trung(self, truoc: pd.DataFrame) -> int:
        """Dem so dong ERA5 chinh thuc trung khoa chinh sau khi bo dong loi/thieu.

        Tham so:
            truoc: bang du lieu ERA5 tho.

        Tra ve:
            So nguyen luong ban ghi trung theo khoa chinh.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        hop_le, _, _ = self._phan_loai_dong_tho(truoc)
        return int(hop_le.duplicated(subset=list(self._KHOA_CHINH)).sum())

    def dem_kieu_sai(self, truoc: pd.DataFrame) -> int:
        """Dem so dong ERA5 chinh thuc co it nhat mot o khong ep duoc kieu.

        Tham so:
            truoc: bang du lieu ERA5 tho.

        Tra ve:
            So nguyen luong dong bi loi ep kieu.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        _, kieu_sai, _ = self._phan_loai_dong_tho(truoc)
        return int(kieu_sai.sum())

    def dem_danh_muc_chuan_hoa(self, truoc: pd.DataFrame) -> int:
        """Tra ve 0 vi ERA5 chi gom du lieu so va thoi gian, khong co danh muc chu.

        Tham so:
            truoc: bang du lieu ERA5 tho.

        Tra ve:
            So nguyen 0.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(truoc)
        return 0


class BoLamSachGeoNames(BoLamSach):
    """Bo lam sach GeoNames thanh bang 'o luoi 0.25 do -> tinh' khong trung khoa."""

    def __init__(
        self,
        quy_tac: LamSachGeoNames,
        cot_su_dung: tuple[str, ...],
    ) -> None:
        """Khoi tao bo lam sach GeoNames voi quy tac va danh sach cot tu cau_hinh.yaml.

        Tham so:
            quy_tac: doi tuong LamSachGeoNames chua ma loc va quy tac chuan hoa.
            cot_su_dung: danh sach cot su dung cua nguon GeoNames.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieu: khi ten nguon hoac danh sach cot_su_dung rong.
        """
        super().__init__("GeoNames")
        if not cot_su_dung:
            raise LoiDuLieu("Danh sach cot_su_dung cua GeoNames khong duoc rong.")
        self._quy_tac = quy_tac
        self._cot_su_dung = tuple(cot_su_dung)

    @property
    def cot_su_dung(self) -> tuple[str, ...]:
        """Tra ve cac cot su dung cua bang GeoNames.

        Tham so:
            Khong co.

        Tra ve:
            Tuple ten cac cot su dung.

        Ngoai le:
            Khong co.
        """
        return self._cot_su_dung

    @staticmethod
    def chuan_hoa_ten_tinh(
        ten: pd.Series,
        tien_to: tuple[str, ...],
        hau_to: tuple[str, ...],
        bang_tra: dict[str, str],
    ) -> pd.Series:
        """Chuan hoa ten tinh khong dau ve dang khop voi cot ten_chuan.

        Tham so:
            ten: Series chua ten tinh (cot asciiname tu GeoNames).
            tien_to: danh sach tien to hanh chinh can bo (vd: tinh, thanh pho).
            hau_to: danh sach hau to tieng Anh can bo (vd: city, province).
            bang_tra: tu dien doi ten ngoai le (vd: hanoi -> ha noi).

        Tra ve:
            Series chuoi ten tinh da chuan hoa chu thuong khong dau.

        Ngoai le:
            Khong co.
        """
        s = ten.astype("string").str.strip().str.lower()
        s = s.str.replace(r"\s*\([^)]*\)", "", regex=True)
        if tien_to:
            mau_tien_to = (
                r"^(?:" + "|".join(re.escape(p.lower()) for p in tien_to) + r")\s+"
            )
            s = s.str.replace(mau_tien_to, "", regex=True)
        if hau_to:
            mau_hau_to = (
                r"\s+(?:" + "|".join(re.escape(h.lower()) for h in hau_to) + r")$"
            )
            s = s.str.replace(mau_hau_to, "", regex=True)
        s = s.str.replace(r"\s+", " ", regex=True).str.strip()
        return s.replace(bang_tra)

    def _mat_na_thieu(self, df: pd.DataFrame) -> pd.Series:
        """Danh dau dong co o rong/NaN o cot su dung hoac ma tinh khong xac dinh."""
        cot = list(self.cot_su_dung)
        thieu_o = pd.Series(False, index=df.index)
        for c in cot:
            s = df[c]
            thieu_o = thieu_o | s.isna() | s.astype("string").str.strip().eq("")
        thieu_an = (
            df["admin1_code"]
            .astype("string")
            .str.strip()
            .eq(self._quy_tac.ma_tinh_khong_xac_dinh)
        )
        return thieu_o | thieu_an

    @ghi_log_buoc("loai_gia_tri_thieu", "bo dong rong o cot su dung va ma tinh '00'")
    def _loai_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai cac dong thieu gia tri tuong minh va thieu an admin1_code=='00'."""
        cot = list(self.cot_su_dung)
        return df.loc[~self._mat_na_thieu(df), cot]

    @ghi_log_buoc("ep_kieu", "chuyen latitude, longitude va population sang dang so")
    def _ep_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep latitude, longitude va population sang kieu so voi errors='coerce'."""
        return df.assign(
            latitude=pd.to_numeric(df["latitude"], errors="coerce"),
            longitude=pd.to_numeric(df["longitude"], errors="coerce"),
            population=pd.to_numeric(df["population"], errors="coerce"),
        )

    @ghi_log_buoc("loai_sai_kieu", "bo dong co toa do hoac dan so khong ep duoc sang so")
    def _loai_sai_kieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo cac dong co latitude, longitude hoac population bi NaN sau khi ep kieu."""
        return df.dropna(subset=["latitude", "longitude", "population"])

    @ghi_log_buoc("loc_quoc_gia_va_phan_loai", "chi giu dia danh VN thuoc lop A va P")
    def _loc_quoc_gia_va_phan_loai(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loc cac dia danh thuoc ma_quoc_gia va ma_phan_loai_can_dung."""
        dieu_kien = df["country_code"].astype("string").str.strip().eq(
            self._quy_tac.ma_quoc_gia
        ) & df["feature_class"].astype("string").str.strip().isin(
            self._quy_tac.ma_phan_loai_can_dung
        )
        return df.loc[dieu_kien]

    @ghi_log_buoc("loai_ma_lich_su", "bo dia danh co feature_code ket thuc bang hau to lich su")
    def _loai_ma_lich_su(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai bo cac don vi hanh chinh lich su co hau to H (vd: ADM1H, ADM3H)."""
        la_lich_su = (
            df["feature_code"]
            .astype("string")
            .str.strip()
            .str.endswith(self._quy_tac.hau_to_ma_lich_su, na=False)
        )
        return df.loc[~la_lich_su]

    @ghi_log_buoc("loc_va_gan_ten_tinh_chuan", "chi giu 34 ma ADM1 chuan va gan ten_chuan")
    def _loc_va_gan_ten_tinh_chuan(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lay bang ma ADM1 tu chinh du lieu, loc ma hop le va gan ten_chuan."""
        adm1 = df.loc[
            df["feature_code"].astype("string").str.strip().eq(
                self._quy_tac.ma_tinh_chuan
            ),
            ["admin1_code", "asciiname"],
        ].drop_duplicates(subset=["admin1_code"], keep="first")

        ten_chuan = self.chuan_hoa_ten_tinh(
            adm1["asciiname"],
            self._quy_tac.tien_to_ten_tinh,
            self._quy_tac.hau_to_ten_tinh,
            self._quy_tac.bang_tra_ten_tinh,
        )
        anh_xa = pd.Series(ten_chuan.to_numpy(), index=adm1["admin1_code"].astype("string"))

        ma_tinh = df["admin1_code"].astype("string").str.strip()
        hop_le = df.loc[ma_tinh.isin(anh_xa.index)]
        return hop_le.assign(
            admin1_code=ma_tinh.loc[hop_le.index],
            ten_chuan=ma_tinh.loc[hop_le.index].map(anh_xa),
        )

    @ghi_log_buoc("gan_o_luoi", "lam tron toa do ve tam o luoi buoc 0.25 do")
    def _gan_o_luoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Them hai cot latitude_grid va longitude_grid theo buoc_luoi."""
        buoc = self._quy_tac.buoc_luoi
        lat_grid = (np.floor(df["latitude"] / buoc + 0.5) * buoc).round(2)
        lon_grid = (np.floor(df["longitude"] / buoc + 0.5) * buoc).round(2)
        return df.assign(latitude_grid=lat_grid, longitude_grid=lon_grid)

    @ghi_log_buoc("khu_trung_o_luoi", "chon 1 tinh dai dien cho moi o luoi 0.25 do")
    def _khu_trung_o_luoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gom ve 1 dong/o luoi theo so_diem giam dan, tong_population giam dan, ma tinh."""
        khong_trung_id = df.drop_duplicates(subset=["geonameid"], keep="first")
        dem_tinh = (
            khong_trung_id.groupby(
                ["latitude_grid", "longitude_grid", "admin1_code", "ten_chuan"],
                as_index=False,
            )
            .agg(
                so_diem=("geonameid", "size"),
                tong_population=("population", "sum"),
            )
            .sort_values(
                [
                    "latitude_grid",
                    "longitude_grid",
                    "so_diem",
                    "tong_population",
                    "admin1_code",
                ],
                ascending=[True, True, False, False, True],
                kind="stable",
            )
        )
        return dem_tinh.drop_duplicates(
            subset=["latitude_grid", "longitude_grid"], keep="first"
        )

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien tron ven quy trinh lam sach GeoNames ma khong sua df goc.

        Tham so:
            df: bang du lieu GeoNames tho dau vao.

        Tra ve:
            Bang o luoi duy nhat gom latitude_grid, longitude_grid,
            admin1_code, ten_chuan, so_diem, tong_population.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac co cot su dung toan gia tri thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(df)
        ket_qua = self._loai_gia_tri_thieu(df)
        ket_qua = self._ep_kieu(ket_qua)
        ket_qua = self._loai_sai_kieu(ket_qua)
        ket_qua = self._loc_quoc_gia_va_phan_loai(ket_qua)
        ket_qua = self._loai_ma_lich_su(ket_qua)
        ket_qua = self._loc_va_gan_ten_tinh_chuan(ket_qua)
        ket_qua = self._gan_o_luoi(ket_qua)
        ket_qua = self._khu_trung_o_luoi(ket_qua)
        return ket_qua.reset_index(drop=True)

    def dem_gia_tri_thieu(self, truoc: pd.DataFrame) -> int:
        """Dem so dong GeoNames co o rong/NaN o cot su dung hoac ma tinh '00'.

        Tham so:
            truoc: bang du lieu GeoNames tho.

        Tra ve:
            So nguyen luong dong thieu gia tri can xu ly.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(truoc)
        return int(self._mat_na_thieu(truoc).sum())

    def dem_kieu_sai(self, truoc: pd.DataFrame) -> int:
        """Dem so dong GeoNames co toa do hoac dan so khong ep duoc sang so.

        Tham so:
            truoc: bang du lieu GeoNames tho.

        Tra ve:
            So nguyen luong dong bi loi ep kieu so.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(truoc)
        loi = pd.Series(False, index=truoc.index)
        for cot in ("latitude", "longitude", "population"):
            goc = truoc[cot].astype("string").str.strip()
            ep_so = pd.to_numeric(truoc[cot], errors="coerce")
            loi = loi | (ep_so.isna() & truoc[cot].notna() & goc.ne(""))
        return int(loi.sum())

    def dem_ban_ghi_trung(self, truoc: pd.DataFrame) -> int:
        """Dem so dong trung geonameid va dong bi gop do trung khoa o luoi 0.25 do.

        Tham so:
            truoc: bang du lieu GeoNames tho.

        Tra ve:
            So nguyen luong ban ghi trung theo khoa nghiep vu.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(truoc)
        self._ghi_log_buoc = False
        try:
            df = self._loai_gia_tri_thieu(truoc)
            df = self._ep_kieu(df)
            df = self._loai_sai_kieu(df)
            df = self._loc_quoc_gia_va_phan_loai(df)
            df = self._loai_ma_lich_su(df)
            df = self._loc_va_gan_ten_tinh_chuan(df)
            df = self._gan_o_luoi(df)
        finally:
            self._ghi_log_buoc = True

        trung_id = int(df.duplicated(subset=["geonameid"]).sum())
        khong_trung_id = df.drop_duplicates(subset=["geonameid"], keep="first")
        trung_luoi = int(
            khong_trung_id.duplicated(subset=["latitude_grid", "longitude_grid"]).sum()
        )
        return trung_id + trung_luoi

    def dem_danh_muc_chuan_hoa(self, truoc: pd.DataFrame) -> int:
        """Dem so ten tinh ADM1 phai sua va so dong mang ma tinh ngoai 34 ma chuan.

        Tham so:
            truoc: bang du lieu GeoNames tho.

        Tra ve:
            So nguyen luong gia tri danh muc duoc chuan hoa hoac loai do sai chuan.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac cot su dung toan thieu.
            LoiThieuCot: khi thieu cot su dung.
        """
        self.kiem_tra_dau_vao(truoc)
        fc = truoc["feature_code"].astype("string").str.strip()
        ma = truoc["admin1_code"].astype("string").str.strip()

        adm1 = truoc.loc[fc.eq(self._quy_tac.ma_tinh_chuan), ["admin1_code", "asciiname"]]
        adm1 = adm1.drop_duplicates(subset=["admin1_code"], keep="first")
        ten_goc = adm1["asciiname"].astype("string").str.strip()
        ten_sau = self.chuan_hoa_ten_tinh(
            adm1["asciiname"],
            self._quy_tac.tien_to_ten_tinh,
            self._quy_tac.hau_to_ten_tinh,
            self._quy_tac.bang_tra_ten_tinh,
        )
        so_ten_sua = int((ten_goc.ne(ten_sau)).sum())

        ma_chuan = set(adm1["admin1_code"].astype("string").str.strip())
        ma_chuan.discard("")
        ma_khong_rong = truoc["admin1_code"].notna() & ma.ne("") & ma.ne(
            self._quy_tac.ma_tinh_khong_xac_dinh
        )
        so_ma_ngoai_chuan = int((ma_khong_rong & ~ma.isin(ma_chuan)).sum())
        return so_ten_sua + so_ma_ngoai_chuan


class BaoCaoLamSach:
    """Tong hop va luu dem 4 chi so khuyet tat giua bang truoc va sau lam sach."""

    KHOA: tuple[str, ...] = (
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    )

    def __init__(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
        bo_lam_sach: BoLamSach,
    ) -> None:
        """Khoi tao bao cao lam sach voi bang truoc, sau va bo lam sach tuong ung.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.
            sau: bang du lieu sau khi lam sach.
            bo_lam_sach: doi tuong BoLamSach da dung de lam sach.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        self._truoc = truoc
        self._sau = sau
        self._bo_lam_sach = bo_lam_sach

    @property
    def so_dong_loai(self) -> int:
        """Tra ve tong so dong giam di giua bang truoc va bang sau.

        Tham so:
            Khong co.

        Tra ve:
            Hieu so dong len(truoc) - len(sau).

        Ngoai le:
            Khong co.
        """
        return len(self._truoc) - len(self._sau)

    @functools.cached_property
    def gia_tri_thieu(self) -> int:
        """Dem va ghi nho so gia tri thieu da xu ly.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong gia tri thieu.

        Ngoai le:
            LoiDuLieu: khi bang truoc khong hop le.
            LoiThieuCot: khi bang truoc thieu cot su dung.
        """
        return self._bo_lam_sach.dem_gia_tri_thieu(self._truoc)

    @functools.cached_property
    def ban_ghi_trung(self) -> int:
        """Dem va ghi nho so ban ghi trung da xu ly.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong ban ghi trung.

        Ngoai le:
            LoiDuLieu: khi bang truoc khong hop le.
            LoiThieuCot: khi bang truoc thieu cot su dung.
        """
        return self._bo_lam_sach.dem_ban_ghi_trung(self._truoc)

    @functools.cached_property
    def kieu_sai(self) -> int:
        """Dem va ghi nho so gia tri sai kieu da xu ly.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong gia tri sai kieu.

        Ngoai le:
            LoiDuLieu: khi bang truoc khong hop le.
            LoiThieuCot: khi bang truoc thieu cot su dung.
        """
        return self._bo_lam_sach.dem_kieu_sai(self._truoc)

    @functools.cached_property
    def danh_muc_chuan_hoa(self) -> int:
        """Dem va ghi nho so gia tri danh muc da chuan hoa.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong gia tri danh muc duoc chuan hoa.

        Ngoai le:
            LoiDuLieu: khi bang truoc khong hop le.
            LoiThieuCot: khi bang truoc thieu cot su dung.
        """
        return self._bo_lam_sach.dem_danh_muc_chuan_hoa(self._truoc)

    def __getitem__(self, khoa: str) -> int:
        """Truy cap gia tri mot chi so thong ke theo ten khoa.

        Tham so:
            khoa: mot trong bon khoa cua KHOA.

        Tra ve:
            Gia tri so nguyen cua chi so tuong ung.

        Ngoai le:
            LoiDuLieu: khi ten khoa khong nam trong KHOA.
        """
        if khoa not in self.KHOA:
            raise LoiDuLieu(f"Khoa thong ke khong hop le: {khoa!r}")
        return int(getattr(self, khoa))

    def __repr__(self) -> str:
        """Tra ve chuoi tom tat bao cao lam sach de ghi nhat ky.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten nguon, so dong vao/ra va so dong bi loai.

        Ngoai le:
            Khong co.
        """
        return (
            f"BaoCaoLamSach(nguon={self._bo_lam_sach.ten_nguon!r}, "
            f"vao={len(self._truoc)}, ra={len(self._sau)}, "
            f"loai={self.so_dong_loai})"
        )

    def thanh_dict(self) -> dict[str, int]:
        """Xuat tu dien dung 4 khoa theo giao dien cong khai Muc 5.2.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien gom 4 khoa gia_tri_thieu, ban_ghi_trung,
            kieu_sai, danh_muc_chuan_hoa.

        Ngoai le:
            LoiDuLieu: khi bang truoc khong hop le.
            LoiThieuCot: khi bang truoc thieu cot su dung.
        """
        ket_qua = {khoa: self[khoa] for khoa in self.KHOA}
        logger.info(
            "%s | thong_ke: %s",
            self._bo_lam_sach.ten_nguon,
            ket_qua,
        )
        return ket_qua


def _chon_bo_lam_sach(df: pd.DataFrame, cau_hinh: CauHinh) -> BoLamSach:
    """Chon bo lam sach phu hop dua tren luoc do cot cua bang dau vao."""
    if df.empty and len(df.columns) == 0:
        raise LoiDuLieu("Bang du lieu dau vao rong va khong co cot.")
    if "valid_time" in df.columns or "tp" in df.columns:
        return BoLamSachERA5(
            cau_hinh.lam_sach.era5,
            cau_hinh.nap.era5.cot_su_dung,
        )
    if "geonameid" in df.columns or "admin1_code" in df.columns:
        return BoLamSachGeoNames(
            cau_hinh.lam_sach.geonames,
            cau_hinh.nap.geonames.cot_su_dung,
        )
    raise LoiThieuCot(
        "Khong nhan dien duoc nguon du lieu (thieu cot dac trung ERA5 hoac GeoNames)."
    )


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu theo cau hinh mac dinh cua du an.

    Tham so:
        df: bang du lieu tho can lam sach (khong bi thay doi).

    Tra ve:
        Bang du lieu moi da duoc lam sach.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        LoiDuLieu: khi bang rong hoac co cot su dung toan gia tri thieu.
        LoiThieuCot: khi bang thieu cot su dung.
    """
    return _chon_bo_lam_sach(df, CauHinh.mac_dinh()).thuc_hien(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke so khuyet tat da xu ly giua bang truoc va bang sau lam sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung bon khoa gia_tri_thieu, ban_ghi_trung,
        kieu_sai va danh_muc_chuan_hoa.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        LoiDuLieu: khi bang truoc rong hoac cot su dung toan thieu.
        LoiThieuCot: khi bang truoc thieu cot su dung.
    """
    bo_lam_sach = _chon_bo_lam_sach(truoc, CauHinh.mac_dinh())
    return BaoCaoLamSach(truoc, sau, bo_lam_sach).thanh_dict()