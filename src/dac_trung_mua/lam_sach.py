"""Mo-dun lam sach va chuan hoa du lieu tho."""

from __future__ import annotations

import logging
import pandas as pd

# Gia su ban dat cac lop ngoai le rieng va lop doc cau hinh o cac tep tuong ung
from .cau_hinh import doc_cau_hinh
from .lop_co_so import LoiThieuCot, LoiDuLieu


logger = logging.getLogger(__name__)


class BoLamSach:
    """Lop thuc hien lam sach du lieu theo tham so tu cau_hinh.yaml."""

    def __init__(self, cau_hinh: dict[str, object]) -> None:
        """
        Khoi tao bo lam sach voi tu dien cau hinh.

        Tham so:
            cau_hinh: Tu dien chua tham so doc tu cau_hinh.yaml.
        """
        self._cau_hinh = cau_hinh

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """
        Kiem tra tinh hop le cua bang du lieu truoc khi lam sach.

        Tham so:
            df: Bang du lieu can kiem tra.

        Ngoai le:
            LoiDuLieu: Khi df rong hoac co cot bat buoc toan gia tri thieu.
            ThieuCot: Khi df thieu mot hoac nhieu cot bat buoc.
        """
        if df.empty:
            raise LoiDuLieu("Bang du lieu dau vao rong.")

        cot_bat_buoc = self._cau_hinh["du_lieu"]["cot_bat_buoc"]

        cot_thieu = [c for c in cot_bat_buoc if c not in df.columns]

        if cot_thieu:
            raise LoiThieuCot(f"Thieu cac cot bat buoc: {cot_thieu}")

        for cot in cot_bat_buoc:
            if df[cot].isna().all():
                raise LoiDuLieu(f"Cot '{cot}' toan gia tri thieu.")

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Thuc hien quy trinh lam sach tren ban sao cua df.

        Tham so:
            df: Bang du lieu goc (khong bi thay doi).

        Tra ve:
            Bang du lieu moi da duoc lam sach.
        """
        self.kiem_tra_dau_vao(df)

        ban_sao = df.copy()
        so_dong_vao = len(ban_sao)

        # 0. Uu tien dong co gia tri tp va expver='0001' truoc '0005'
        ban_sao = (
            ban_sao.assign(_tp_na=ban_sao["tp"].isna())
            .sort_values(["_tp_na", "expver"])
            .drop_duplicates(subset=["valid_time", "latitude", "longitude"], keep="first")
            .drop(columns=["_tp_na"])
        )

        # 1. Xoa han cot number va expver
        ban_sao = ban_sao.drop(columns=["number", "expver"], errors="ignore")

        # 2. Chuan hoa kieu du lieu cho cac cot va dua cot valid_time ve UTC+7
        ban_sao["valid_time"] = pd.to_datetime(ban_sao["valid_time"], errors="coerce") + pd.Timedelta(hours=7)
        ban_sao["latitude"] = pd.to_numeric(ban_sao["latitude"], errors="coerce").astype("Float32")
        ban_sao["longitude"] = pd.to_numeric(ban_sao["longitude"], errors="coerce").astype("Float32")

        # 3. Chuyen don vi cot tp tu m qua mm va khu nhieu so hoc am gan 0
        ban_sao["tp"] = pd.to_numeric(ban_sao["tp"], errors="coerce").astype("Float64") * 1000
        ban_sao.loc[(ban_sao["tp"] < 0) & (ban_sao["tp"] > -1e-3), "tp"] = 0.0

        # 4. Loai bo khoa chinh bi loi ep kieu va xu ly ban ghi trung lap
        ban_sao = ban_sao.dropna(subset=["valid_time", "latitude", "longitude"])
        ban_sao = ban_sao.drop_duplicates(subset=["valid_time", "latitude", "longitude"], keep="first")

        # 5. Xu ly gia tri thieu va loc nguong theo self._cau_hinh["nguong"]["lam_sach"]
        nguong = self._cau_hinh.get("nguong", {}).get("lam_sach", {})
        ban_sao = ban_sao.dropna(subset=["tp"])
        if "tp_min" in nguong:
            ban_sao = ban_sao[ban_sao["tp"] >= nguong["tp_min"]]
        if "tp_max" in nguong:
            ban_sao = ban_sao[ban_sao["tp"] <= nguong["tp_max"]]

        ban_sao = ban_sao.reset_index(drop=True)
        so_dong_ra = len(ban_sao)

        logger.info(
            f"Lam sach xong: vao={so_dong_vao}, ra={so_dong_ra}, bi_loai={so_dong_vao - so_dong_ra}"
        )

        return ban_sao


    def tinh_thong_ke(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame,
    ) -> dict[str, int]:
        """
        Thong ke so luong o/dong da xu ly giua hai bang truoc va sau.

        Tham so:
            truoc: Bang du lieu truoc khi lam sach.
            sau: Bang du lieu sau khi lam sach.

        Tra ve:
            Tu dien gom 4 khoa:
            gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
        """
        cot_kiem_tra = self._cau_hinh["danh_sach_cot_bat_buoc"]["era5"]

        # 1. Dem so o sai kieu du lieu (ban dau khong NaN nhung ep kieu bi NaN/NaT)
        kieu_sai = 0
        for cot in cot_kiem_tra:
            khong_thieu_goc = truoc[cot].notna()
            if cot == "valid_time":
                ep_kieu = pd.to_datetime(truoc[cot], errors="coerce")
            else:
                ep_kieu = pd.to_numeric(truoc[cot], errors="coerce")
            kieu_sai += int((khong_thieu_goc & ep_kieu.isna()).sum())

        # 2. Hop nhat expver (neu co) giong Buoc 0 cua thuc_hien
        # Tranh dem nham phan bu cheo giua '0001' va '0005' la thieu hoac trung
        if "expver" in truoc.columns and "tp" in truoc.columns:
            bang_hop_nhat = (
                truoc.assign(_tp_na=truoc["tp"].isna())
                .sort_values(["_tp_na", "expver"])
                .drop_duplicates(
                    subset=["valid_time", "latitude", "longitude"],
                    keep="first",
                )
                .drop(columns=["_tp_na"])
            )
        else:
            bang_hop_nhat = truoc

        # 3. Dem tong so o gia tri thieu (NaN) tren cac cot du lieu chinh
        gia_tri_thieu = int(bang_hop_nhat[cot_kiem_tra].isna().sum().sum())

        # 4. Dem so ban ghi trung lap theo khoa chinh (sau khi da hop nhat expver)
        khoa_chinh = [
            c for c in ["valid_time", "latitude", "longitude"]
            if c in bang_hop_nhat.columns
        ]
        ban_ghi_trung = (
            int(bang_hop_nhat.duplicated(subset=khoa_chinh).sum())
            if khoa_chinh
            else 0
        )

        # 5. Dem so o danh muc da duoc chuan hoa theo cau_hinh["chuan_hoa_danh_muc"]
        danh_muc_chuan_hoa = 0
        quy_tac_dm = self._cau_hinh.get("chuan_hoa_danh_muc", {})
        if isinstance(quy_tac_dm, dict):
            for cot, anh_xa in quy_tac_dm.items():
                if cot in truoc.columns and isinstance(anh_xa, dict):
                    goc = truoc[cot].dropna().astype("string")
                    da_sua = goc.str.strip().replace(anh_xa)
                    danh_muc_chuan_hoa += int((goc != da_sua).sum())

        return {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": ban_ghi_trung,
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }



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
    cau_hinh = doc_cau_hinh("cau_hinh.yaml")

    bo_lam_sach = BoLamSach(cau_hinh)

    return bo_lam_sach.thuc_hien(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame
) -> dict[str, int]:
    """
    Thong ke ket qua lam sach giua bang truoc va bang sau.

    Tham so:
        truoc: Bang du lieu truoc khi lam sach.
        sau: Bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien chua so luong da xu ly theo 4 loai khuyet tat.
    """
    cau_hinh = doc_cau_hinh("cau_hinh.yaml")

    bo_lam_sach = BoLamSach(cau_hinh)

    return bo_lam_sach.tinh_thong_ke(truoc, sau)
