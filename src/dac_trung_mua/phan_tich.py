"""Hop nhat ba nguon du lieu va phan tich dac trung phan bo mua theo gio va mien."""

import logging

import pandas as pd

from .cau_hinh import CauHinh, CauHinhPhanTich
from .lop_co_so import BoNapDuLieu, LoiDuLieu

logger = logging.getLogger(__name__)


class BoHopNhat:
    """Hop nhat ERA5 sach, GeoNames sach va bang tra tinh-mien thanh bang phan tich."""

    _COT_ERA5: tuple[str, ...] = ("valid_time", "latitude", "longitude", "tp")
    _COT_GEONAMES: tuple[str, ...] = (
        "latitude_grid",
        "longitude_grid",
        "admin1_code",
        "ten_chuan",
    )
    _COT_TINH_MIEN: tuple[str, ...] = (
        "ten_chuan",
        "ten_tinh",
        "vung_kt_xh",
        "mien",
        "mien_day_du",
    )

    def __init__(self, quy_tac: CauHinhPhanTich) -> None:
        """Khoi tao bo hop nhat voi quy tac thoi gian va nguong mua.

        Tham so:
            quy_tac: doi tuong CauHinhPhanTich tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        self._quy_tac = quy_tac

    @property
    def quy_tac(self) -> CauHinhPhanTich:
        """Tra ve doi tuong cau hinh phan tich dang ap dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinhPhanTich.

        Ngoai le:
            Khong co.
        """
        return self._quy_tac

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien gon cua bo hop nhat.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien khoang thoi gian phan tich cua bo hop nhat.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoHopNhat(ngay_bat_dau={self._quy_tac.ngay_bat_dau!r}, "
            f"ngay_ket_thuc={self._quy_tac.ngay_ket_thuc!r})"
        )

    def hop_nhat(
        self,
        era5_sach: pd.DataFrame,
        geonames_sach: pd.DataFrame,
        tinh_mien: pd.DataFrame,
    ) -> pd.DataFrame:
        """Ghep ERA5 voi GeoNames theo o luoi 0.25 do, roi ghep tinh_mien theo ten_chuan.

        Tham so:
            era5_sach: bang ERA5 da lam sach (valid_time, latitude, longitude, tp).
            geonames_sach: bang GeoNames da khong trung o luoi (latitude_grid,
                longitude_grid, admin1_code, ten_chuan).
            tinh_mien: bang tra cuu tinh - vung - mien (ten_chuan, ten_tinh,
                vung_kt_xh, mien, mien_day_du).

        Tra ve:
            Bang du lieu dat lien da hop nhat, loc dung giai doan va gan cot dan xuat.

        Ngoai le:
            LoiDuLieu: khi co bang rong hoac khoa ben phai bi trung gay nhan ban dong.
            LoiThieuCot: khi thieu cot khoa ghep.
        """
        for ten, bang in (
            ("ERA5", era5_sach),
            ("GeoNames", geonames_sach),
            ("TinhMien", tinh_mien),
        ):
            if bang.empty:
                raise LoiDuLieu(f"Bang {ten} rong, khong the hop nhat.")

        BoNapDuLieu.kiem_tra_cot(era5_sach, self._COT_ERA5)
        BoNapDuLieu.kiem_tra_cot(geonames_sach, self._COT_GEONAMES)
        BoNapDuLieu.kiem_tra_cot(tinh_mien, self._COT_TINH_MIEN)

        if geonames_sach.duplicated(subset=["latitude_grid", "longitude_grid"]).any():
            raise LoiDuLieu(
                "Bang GeoNames van con trung khoa o luoi (latitude_grid, longitude_grid)."
            )

        bang_gn = geonames_sach.copy()
        bang_gn["ten_chuan"] = (
            bang_gn["ten_chuan"].astype("string").str.strip().str.lower()
        )
        bang_tm = tinh_mien.copy()
        bang_tm["ten_chuan"] = (
            bang_tm["ten_chuan"].astype("string").str.strip().str.lower()
        )
        if bang_tm.duplicated(subset=["ten_chuan"]).any():
            logger.warning("hop_nhat | Bang tinh_mien co ten_chuan trung, giu dong dau.")
            bang_tm = bang_tm.drop_duplicates(subset=["ten_chuan"], keep="first")

        # 1. Ghep GeoNames voi tinh_mien de kiem tra khoa khong khop
        luoi_mien = bang_gn.merge(
            bang_tm[list(self._COT_TINH_MIEN)],
            on="ten_chuan",
            how="left",
            validate="many_to_one",
            indicator=True,
        )
        khop_mien = (luoi_mien["_merge"] == "both") & luoi_mien["mien"].notna()
        so_o_khong_khop_mien = int((~khop_mien).sum())
        if so_o_khong_khop_mien > 0:
            logger.warning(
                "hop_nhat | Co %d o luoi GeoNames khong khop tinh_mien.csv, se loai bo.",
                so_o_khong_khop_mien,
            )
            luoi_mien = luoi_mien.loc[khop_mien]
        luoi_mien = luoi_mien.drop(columns=["_merge"])

        # 2. Ghep ERA5 voi luoi dat lien Viet Nam
        vao_era5 = len(era5_sach)
        cot_luoi = ["latitude_grid", "longitude_grid", "admin1_code", *self._COT_TINH_MIEN]
        ket_qua = era5_sach.merge(
            luoi_mien[cot_luoi],
            left_on=["latitude", "longitude"],
            right_on=["latitude_grid", "longitude_grid"],
            how="inner",
            validate="many_to_one",
        ).drop(columns=["latitude_grid", "longitude_grid"])

        logger.info(
            "hop_nhat | era5_x_geonames: vao=%d khop_dat_lien=%d ngoai_dat_lien=%d",
            vao_era5,
            len(ket_qua),
            vao_era5 - len(ket_qua),
        )

        # 3. Loc dung giai doan cau hoi phan tich
        bat_dau = pd.Timestamp(self._quy_tac.ngay_bat_dau)
        ket_thuc = pd.Timestamp(self._quy_tac.ngay_ket_thuc)
        truoc_loc_ngay = len(ket_qua)
        ket_qua = ket_qua.loc[ket_qua["valid_time"].between(bat_dau, ket_thuc)]
        logger.info(
            "hop_nhat | loc_giai_doan [%s -> %s]: vao=%d ra=%d loai=%d",
            self._quy_tac.ngay_bat_dau,
            self._quy_tac.ngay_ket_thuc,
            truoc_loc_ngay,
            len(ket_qua),
            truoc_loc_ngay - len(ket_qua),
        )

        if ket_qua.empty:
            raise LoiDuLieu("Khong con du lieu sau khi hop nhat va loc giai doan.")

        return BoPhanTich(self._quy_tac).gan_cot_dan_xuat(ket_qua)


class BoPhanTich:
    """Tinh cac bang tong hop va tra loi cau hoi phan tich mua theo gio va mien."""

    _COT_CUONG_DO_MUA: tuple[str, ...] = (
        "cuong_do_tb_gio_mua_mm",
        "cuong_do_trung_vi_mm",
        "cuong_do_p90_mm",
        "do_lech_chuan_mm",
    )
    _COT_LAM_TRON: tuple[str, ...] = (
        "tan_suat_mua_pct",
        "cuong_do_tb_chung_mm",
        *_COT_CUONG_DO_MUA,
    )

    def __init__(self, quy_tac: CauHinhPhanTich) -> None:
        """Khoi tao bo phan tich voi cau hinh nguong mua va khung gio.

        Tham so:
            quy_tac: doi tuong CauHinhPhanTich tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        self._quy_tac = quy_tac

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien gon cua bo phan tich.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien nguong mua va khung gio tan tam dang ap dung.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoPhanTich(nguong_mua_mm={self._quy_tac.nguong_gio_mua_mm!r}, "
            f"tan_tam={self._quy_tac.khung_gio_tan_tam!r})"
        )

    @property
    def quy_tac(self) -> CauHinhPhanTich:
        """Tra ve doi tuong cau hinh phan tich hien tai.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinhPhanTich.

        Ngoai le:
            Khong co.
        """
        return self._quy_tac

    def _anh_xa_gio_sang_khung(self) -> dict[int, str]:
        """Tao tu dien anh xa tung gio (0..23) sang nhan khung_gio theo cau hinh."""
        anh_xa: dict[int, str] = {}
        for kg in self._quy_tac.khung_gio:
            for g in range(kg.gio_bat_dau, kg.gio_ket_thuc + 1):
                anh_xa[g] = kg.nhan
        return anh_xa

    def gan_cot_dan_xuat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Bo sung cac cot gio, thang, khung_gio va co_mua neu chua co.

        Theo quy uoc tich luy 1 gio (accum) cua ERA5, moc valid_time = t phan anh
        luong mua tu (t - 1 gio) den t; do do gio va thang duoc trich tu (valid_time - 1h)
        de gio = x tuong ung chinh xac khoang vat ly [x:00, x+1:00).

        Tham so:
            df: bang du lieu sach co cot valid_time va tp.

        Tra ve:
            Bang moi da co du cac cot dan xuat phuc vu tong hop.

        Ngoai le:
            LoiDuLieu: khi df rong, valid_time/tp loi hoac mien ngoai cau hinh.
            LoiThieuCot: khi thieu valid_time hoac tp.
        """
        if df.empty:
            raise LoiDuLieu("Bang du lieu phan tich rong.")
        BoNapDuLieu.kiem_tra_cot(df, ("valid_time", "tp"))

        ket_qua = df.copy()
        tg = pd.to_datetime(ket_qua["valid_time"], errors="coerce")
        if tg.isna().any():
            raise LoiDuLieu("Cot 'valid_time' co gia tri thieu hoac sai dinh dang.")

        tp_so = pd.to_numeric(ket_qua["tp"], errors="coerce")
        if tp_so.isna().all():
            raise LoiDuLieu("Cot 'tp' toan gia tri thieu hoac khong phai so.")
        ket_qua["tp"] = tp_so

        tg_mua = tg - pd.Timedelta(hours=1)
        if "gio" not in ket_qua.columns:
            ket_qua["gio"] = tg_mua.dt.hour.astype("int8")
        if "thang" not in ket_qua.columns:
            ket_qua["thang"] = tg_mua.dt.month.astype("int8")
        if "khung_gio" not in ket_qua.columns:
            thu_tu_kg = [kg.nhan for kg in self._quy_tac.khung_gio]
            kieu_kg = pd.CategoricalDtype(categories=thu_tu_kg, ordered=True)
            ket_qua["khung_gio"] = (
                ket_qua["gio"].map(self._anh_xa_gio_sang_khung()).astype(kieu_kg)
            )
        if "co_mua" not in ket_qua.columns:
            ket_qua["co_mua"] = ket_qua["tp"] >= self._quy_tac.nguong_gio_mua_mm
        if "mien" in ket_qua.columns:
            mien_hop_le = ket_qua["mien"].where(
                ket_qua["mien"].isin(self._quy_tac.thu_tu_mien)
            )
            if mien_hop_le.isna().all():
                raise LoiDuLieu(
                    "Cot 'mien' khong co gia tri nao thuoc danh sach mien trong cau hinh."
                )
            kieu_mien = pd.CategoricalDtype(
                categories=list(self._quy_tac.thu_tu_mien), ordered=True
            )
            ket_qua["mien"] = mien_hop_le.astype(kieu_mien)
        return ket_qua

    def _tong_hop_da_gan_cot(
        self, du_lieu: pd.DataFrame, theo: list[str]
    ) -> pd.DataFrame:
        """Thuc hien groupby thong ke mo ta tren bang da goi gan_cot_dan_xuat()."""
        BoNapDuLieu.kiem_tra_cot(du_lieu, theo)
        for cot in theo:
            if du_lieu[cot].isna().all():
                raise LoiDuLieu(f"Cot nhom '{cot}' toan gia tri thieu.")

        chung = (
            du_lieu.groupby(theo, observed=True, as_index=False)
            .agg(
                so_gio_quan_trac=("tp", "count"),
                so_gio_mua=("co_mua", "sum"),
                cuong_do_tb_chung_mm=("tp", "mean"),
            )
        )
        chung["so_gio_mua"] = chung["so_gio_mua"].astype("int64")
        chung["tan_suat_mua_pct"] = (
            chung["so_gio_mua"] / chung["so_gio_quan_trac"] * 100.0
        )

        du_lieu_mua = du_lieu.loc[du_lieu["co_mua"]]
        if du_lieu_mua.empty:
            for cot in self._COT_CUONG_DO_MUA:
                chung[cot] = 0.0
            ket_qua = chung
        else:
            nhom_mua = du_lieu_mua.groupby(theo, observed=True)["tp"]
            chi_tiet_mua = nhom_mua.agg(
                cuong_do_tb_gio_mua_mm="mean",
                cuong_do_trung_vi_mm="median",
                do_lech_chuan_mm="std",
            ).reset_index()
            p90 = (
                nhom_mua.quantile(0.90)
                .reset_index()
                .rename(columns={"tp": "cuong_do_p90_mm"})
            )
            chi_tiet_mua = chi_tiet_mua.merge(p90, on=theo, how="left")
            ket_qua = chung.merge(chi_tiet_mua, on=theo, how="left")
            for cot in self._COT_CUONG_DO_MUA:
                ket_qua[cot] = ket_qua[cot].fillna(0.0)

        cac_cot_lam_tron = list(self._COT_LAM_TRON)
        ket_qua[cac_cot_lam_tron] = ket_qua[cac_cot_lam_tron].round(4)
        return ket_qua.sort_values(theo).reset_index(drop=True)

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop tan suat mua va cuong do mua theo danh sach cot nhom.

        Tham so:
            df: bang du lieu da lam sach va hop nhat.
            theo: danh sach ten cot dung de gom nhom (vd: ['mien', 'khung_gio']).

        Tra ve:
            Bang thong ke mo ta gom so_gio_quan_trac, so_gio_mua, tan_suat_mua_pct,
            cuong_do_tb_chung_mm, cuong_do_tb_gio_mua_mm, cuong_do_trung_vi_mm,
            cuong_do_p90_mm va do_lech_chuan_mm.

        Ngoai le:
            LoiDuLieu: khi df rong, danh sach `theo` rong hoac cot nhom toan thieu.
            LoiThieuCot: khi mot cot trong `theo` khong co trong df.
        """
        if df.empty:
            raise LoiDuLieu("Bang du lieu tong hop rong.")
        if not theo:
            raise LoiDuLieu("Danh sach cot nhom `theo` khong duoc rong.")

        du_lieu = self.gan_cot_dan_xuat(df)
        return self._tong_hop_da_gan_cot(du_lieu, theo)

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac so lieu tra loi truc tiep cau hoi phan tich cua nhom.

        Tham so:
            df: bang du lieu da lam sach va hop nhat co cot mien.

        Tra ve:
            Tu dien cac con so va chuoi tra loi cho ket_qua/tom_tat.json.

        Ngoai le:
            LoiDuLieu: khi df rong hoac khong co nhom khung_gio hop le.
            LoiThieuCot: khi thieu cot mien, valid_time hoac tp.
        """
        du_lieu = self.gan_cot_dan_xuat(df)
        BoNapDuLieu.kiem_tra_cot(du_lieu, ("mien",))

        theo_kg = self._tong_hop_da_gan_cot(du_lieu, ["khung_gio"])
        if theo_kg.empty:
            raise LoiDuLieu("Khong co nhom khung_gio hop le de tra loi cau hoi.")
        theo_mien_kg = self._tong_hop_da_gan_cot(du_lieu, ["mien", "khung_gio"])

        dong_kg_dinh = theo_kg.loc[theo_kg["tan_suat_mua_pct"].idxmax()]

        tan_tam_nhan = self._quy_tac.khung_gio_tan_tam
        dong_tan_tam = theo_kg.loc[theo_kg["khung_gio"].astype(str) == tan_tam_nhan]
        ts_tan_tam_tq = (
            float(dong_tan_tam["tan_suat_mua_pct"].iloc[0])
            if not dong_tan_tam.empty
            else 0.0
        )

        ket_qua: dict[str, object] = {
            "khung_gio_dinh_toan_quoc": str(dong_kg_dinh["khung_gio"]),
            "tan_suat_khung_gio_dinh_pct": round(
                float(dong_kg_dinh["tan_suat_mua_pct"]), 2
            ),
            "tan_suat_tan_tam_toan_quoc_pct": round(ts_tan_tam_tq, 2),
            "tan_tam_la_cao_nhat_toan_quoc": (
                "Co" if str(dong_kg_dinh["khung_gio"]) == tan_tam_nhan else "Khong"
            ),
        }

        for mien in self._quy_tac.thu_tu_mien:
            nhom = theo_mien_kg.loc[theo_mien_kg["mien"].astype(str) == mien]
            if nhom.empty:
                continue
            dinh_m = nhom.loc[nhom["tan_suat_mua_pct"].idxmax()]
            tt_m = nhom.loc[nhom["khung_gio"].astype(str) == tan_tam_nhan]
            ten_viet_thuong = mien.lower()
            ket_qua[f"khung_gio_dinh_{ten_viet_thuong}"] = str(dinh_m["khung_gio"])
            ket_qua[f"tan_suat_dinh_{ten_viet_thuong}_pct"] = round(
                float(dinh_m["tan_suat_mua_pct"]), 2
            )
            ket_qua[f"tan_suat_tan_tam_{ten_viet_thuong}_pct"] = (
                round(float(tt_m["tan_suat_mua_pct"].iloc[0]), 2)
                if not tt_m.empty
                else 0.0
            )

        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu mua theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        LoiDuLieu: khi df rong hoac `theo` rong.
        LoiThieuCot: khi mot ten cot trong `theo` khong co trong df.
    """
    return BoPhanTich(CauHinh.mac_dinh().phan_tich).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac chi so tra loi cau hoi phan tich cua du an.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.

    Tra ve:
        Tu dien chua cac chi so ket qua chinh cho tom_tat.json.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        LoiDuLieu: khi df rong.
        LoiThieuCot: khi thieu cot bat buoc de phan tich.
    """
    return BoPhanTich(CauHinh.mac_dinh().phan_tich).tra_loi_cau_hoi(df)
