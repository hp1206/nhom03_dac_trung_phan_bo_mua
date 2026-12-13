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
            DuLieuRong: Khi df rong hoac co cot bat buoc toan gia tri thieu.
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
        # 0. Xoa cac cot khong can thiet
        ban_sao = ban_sao.drop(columns=["number", "expver"], errors= "ignore")
        # 1. Chuan hoa kieu du lieu (vi du: ep kieu ngay gio, ep kieu so)
        ban_sao["valid_time"] = pd.to_datetime(ban_sao["valid_time"], errors="coerce")
        ban_sao["latitude"] = pd.to_numeric(ban_sao["latitude"], errors="coerce").astype("Float32")
        ban_sao["longitude"] = pd.to_numeric(ban_sao["longitude"], errors="coerce").astype("Float32")
        ban_sao["tp"] = pd.to_numeric(ban_sao["tp"], errors="coerce").astype("Float64")
        # 2. Chuan hoa danh muc theo quy tac trong self._cau_hinh["chuan_hoa_danh_muc"]

        # 3. Xu ly ban ghi trung lap (drop_duplicates)
        ban_sao = ban_sao.drop_duplicates(subset=["valid_time", "latitude", "longitude"])
        # 4. Xu ly gia tri thieu va loc nguong theo self._cau_hinh["nguong"]["lam_sach"]

        so_dong_ra = len(ban_sao)

        logger.info(
            "Lam sach xong: vao=%d, ra=%d, bi_loai=%d",
            so_dong_vao,
            so_dong_ra,
            so_dong_vao - so_dong_ra,
        )

        return ban_sao

    def tinh_thong_ke(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame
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
        # Tinh toan chinh xac so lieu dua tren quy tac trong self._cau_hinh

        return {
            "gia_tri_thieu": int(...),
            "ban_ghi_trung": int(...),
            "kieu_sai": int(...),
            "danh_muc_chuan_hoa": int(...),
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
