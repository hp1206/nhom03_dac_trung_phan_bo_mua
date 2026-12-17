"""Lop truu tuong va lop dung chung cho du an"""

from abc import ABC, abstractmethod
from collections.abc import Iterable
from pathlib import Path

import pandas as pd


class LoiDuAn(Exception):
    """Lop cha cua moi thong bao loi"""
    

class LoiCauHinh(LoiDuAn):
    """cau_hinh.yaml thieu khoa, sai kieu hoac gia tri sai."""
    
    
class LoiThieuCot(LoiDuAn):
    """Bang du lieu thieu it nhat 1 cot."""
        
    
class LoiDuLieu(LoiDuAn):
    """Tep du lieu khong ton tai, rong hoac sai rang buoc."""
    
    
class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac bo nap du lieu."""

    def __init__(self, ten_nguon: str) -> None:
        """Khoi tao bo nap du lieu voi ten nguon mo ta.

        Tham so:
            ten_nguon: ten dinh danh cua nguon du lieu.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieu: khi ten_nguon rong hoac khong phai chuoi.
        """
        if not isinstance(ten_nguon, str) or not ten_nguon.strip():
            raise LoiDuLieu("Ten nguon du lieu khong duoc rong.")
        self._ten_nguon = ten_nguon.strip()
        
    @property
    def ten_nguon(self) -> str:
        """Tra ve ten nguon du lieu cua bo nap.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ten nguon du lieu.

        Ngoai le:
            Khong co.
        """
        return self._ten_nguon
    
    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong de ghi nhat ky va go loi.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien lop va ten nguon.

        Ngoai le:
            Khong co.
        """
        return (
            f"{self.__class__.__name__}"
            f"(ten_nguon={self._ten_nguon!r})"
        )

    @staticmethod
    def kiem_tra_tep(duong_dan: str | Path) -> Path:
        """Kiem tra tep dau vao co ton tai va la tep hop le hay khong.

        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu.

        Tra ve:
            Doi tuong Path da chuan hoa.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai hoac khong phai la tep.
        """
        path = Path(duong_dan)
        if not path.exists() or not path.is_file():
            raise LoiDuLieu(f"Khong tim thay tep du lieu: {path}")
        return path
    
    @staticmethod
    def kiem_tra_cot(
        df: pd.DataFrame,
        cot_su_dung: Iterable[str],
    ) -> None:
        """Kiem tra bang du lieu co du cac cot su dung hay khong.

        Tham so:
            df: bang du lieu can kiem tra.
            cot_su_dung: tap hop ten cot phai co trong df.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiThieuCot: khi thieu mot hoac nhieu cot su dung.
        """
        thieu = [cot for cot in cot_su_dung if cot not in df.columns]
        if thieu:
            raise LoiThieuCot(
                f"Thieu cac cot su dung: {', '.join(thieu)}"
            )
            
    @abstractmethod
    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.

        Ngoai le:
            LoiDuLieu: khi tep khong doc duoc hoac rong.
        """
        
    def nap_nhieu(self, ds_duong_dan: Iterable[str | Path]) -> pd.DataFrame:
        """Nap nhieu tep cung dinh dang va noi thanh mot DataFrame.

        Tham so:
            ds_duong_dan: tap hop cac duong dan toi tep du lieu.

        Tra ve:
            Bang DataFrame da noi tat ca cac tep theo thu tu truyen vao.

        Ngoai le:
            LoiDuLieu: khi danh sach duong dan rong hoac co tep khong doc duoc.
        """
        cac_bang = [self.nap(duong_dan) for duong_dan in ds_duong_dan]
        if not cac_bang:
            raise LoiDuLieu("Danh sach duong dan can nap khong duoc rong.")
        return pd.concat(cac_bang, ignore_index=True)


class BoLamSach(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac bo lam sach du lieu."""

    def __init__(self, ten_nguon: str) -> None:
        """Khoi tao bo lam sach voi ten nguon mo ta.

        Tham so:
            ten_nguon: ten dinh danh cua nguon du lieu.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieu: khi ten_nguon rong hoac khong phai chuoi.
        """
        if not isinstance(ten_nguon, str) or not ten_nguon.strip():
            raise LoiDuLieu("Ten nguon du lieu khong duoc rong.")
        self._ten_nguon = ten_nguon.strip()
        self._ghi_log_buoc = True

    @property
    def ten_nguon(self) -> str:
        """Tra ve ten nguon du lieu cua bo lam sach.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ten nguon du lieu.

        Ngoai le:
            Khong co.
        """
        return self._ten_nguon

    @property
    @abstractmethod
    def cot_su_dung(self) -> tuple[str, ...]:
        """Tra ve danh sach cac cot su dung phai co trong bang dau vao.

        Tham so:
            Khong co.

        Tra ve:
            Tuple chua ten cac cot su dung.

        Ngoai le:
            Khong co.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien doi tuong de ghi nhat ky va go loi.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien lop va ten nguon.

        Ngoai le:
            Khong co.
        """
        return (
            f"{self.__class__.__name__}"
            f"(ten_nguon={self._ten_nguon!r})"
        )

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra 3 ca bien dau vao: bang rong, thieu cot, cot toan thieu.

        Tham so:
            df: bang du lieu tho can kiem tra.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuLieu: khi bang rong hoac co cot su dung toan gia tri thieu.
            LoiThieuCot: khi bang thieu it nhat mot cot su dung.
        """
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu {self._ten_nguon} rong.")

        BoNapDuLieu.kiem_tra_cot(df, self.cot_su_dung)

        for cot in self.cot_su_dung:
            series = df[cot]
            if series.isna().all():
                raise LoiDuLieu(
                    f"Cot '{cot}' cua {self._ten_nguon} toan gia tri thieu."
                )
            if pd.api.types.is_string_dtype(series) or series.dtype == object:
                la_rong = series.isna() | series.astype("string").str.strip().eq("")
                if la_rong.all():
                    raise LoiDuLieu(
                        f"Cot '{cot}' cua {self._ten_nguon} toan gia tri thieu."
                    )

    @abstractmethod
    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu tren ban sao, khong sua df truyen vao.

        Tham so:
            df: bang du lieu tho dau vao.

        Tra ve:
            Bang du lieu moi da duoc lam sach.

        Ngoai le:
            LoiDuLieu: khi du lieu dau vao rong hoac toan gia tri thieu.
            LoiThieuCot: khi thieu cot su dung.
        """

    @abstractmethod
    def dem_gia_tri_thieu(self, truoc: pd.DataFrame) -> int:
        """Dem so dong/o gia tri thieu trong bang tho truoc khi lam sach.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.

        Tra ve:
            So nguyen luong gia tri thieu can xu ly.

        Ngoai le:
            LoiDuLieu: khi bang dau vao khong hop le.
            LoiThieuCot: khi thieu cot su dung.
        """

    @abstractmethod
    def dem_ban_ghi_trung(self, truoc: pd.DataFrame) -> int:
        """Dem so ban ghi trung theo khoa nghiep vu trong bang tho.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.

        Tra ve:
            So nguyen luong ban ghi trung can xu ly.

        Ngoai le:
            LoiDuLieu: khi bang dau vao khong hop le.
            LoiThieuCot: khi thieu cot su dung.
        """

    @abstractmethod
    def dem_kieu_sai(self, truoc: pd.DataFrame) -> int:
        """Dem so dong/o co kieu du lieu sai (khong ep kieu duoc) trong bang tho.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.

        Tra ve:
            So nguyen luong gia tri sai kieu can xu ly.

        Ngoai le:
            LoiDuLieu: khi bang dau vao khong hop le.
            LoiThieuCot: khi thieu cot su dung.
        """

    @abstractmethod
    def dem_danh_muc_chuan_hoa(self, truoc: pd.DataFrame) -> int:
        """Dem so gia tri danh muc chua chuan hoa trong bang tho.

        Tham so:
            truoc: bang du lieu truoc khi lam sach.

        Tra ve:
            So nguyen luong gia tri danh muc da/can chuan hoa.

        Ngoai le:
            LoiDuLieu: khi bang dau vao khong hop le.
            LoiThieuCot: khi thieu cot su dung.
        """