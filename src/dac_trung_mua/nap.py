"""Cac lop nap du lieu tu ERA5 (.nc), GeoNames (.txt), tinh_mien (.csv) va tai bo dem API."""

import csv
import logging
from pathlib import Path

import pandas as pd
import xarray as xr

from .cau_hinh import CauHinh, NapERA5, NapGeoNames, NapTinhMien, TaiApiERA5
from .lop_co_so import BoNapDuLieu, LoiDuLieu

logger = logging.getLogger(__name__)


class BoNapGeoNames(BoNapDuLieu):
    """Bo nap du lieu GeoNames tu tep TXT."""

    def __init__(self, quy_tac: NapGeoNames) -> None:
        """Khoi tao bo nap GeoNames theo cau hinh danh sach cot.

        Tham so:
            quy_tac: cau hinh NapGeoNames doc tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        super().__init__("GeoNames")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu tho.

        Tra ve:
            Bang DataFrame chua du lieu vua nap.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong,
                sai bang ma hoac khong doc duoc.
            LoiThieuCot: ksrc/dac_trung_mua/bieu_do.pyhi tep thieu mot hoac nhieu cot can dung.
        """
        tep = self.kiem_tra_tep(duong_dan)
        ten_cot = self._quy_tac.danh_sach_cot

        try:
            df = pd.read_csv(
                tep,
                sep="\t",
                header=None,
                names=ten_cot,
                dtype=str,
                keep_default_na=False,
                quoting=csv.QUOTE_NONE,
                encoding="utf-8",
            )
        except (
            OSError,
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError,
        ) as exc:
            raise LoiDuLieu(f"Khong the doc tep {tep}: {exc}") from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")

        return df[list(self._quy_tac.cot_su_dung)].copy()


class BoNapERA5(BoNapDuLieu):
    """Bo nap du lieu cho du lieu ERA5."""

    def __init__(self, quy_tac: NapERA5) -> None:
        """Khoi tao bo nap ERA5 theo cau hinh bien va cot su dung.

        Tham so:
            quy_tac: cau hinh NapERA5 doc tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        super().__init__("ERA5")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc du lieu tho tu tep .nc va tra ve bang pandas.DataFrame.

        Tham so:
            duong_dan: duong dan toi tep du lieu ERA5 dinh dang .nc.

        Tra ve:
            Bang DataFrame chua cac cot su dung theo cau hinh.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong
                hoac khong doc duoc.
            LoiThieuCot: khi tep thieu mot hoac nhieu cot su dung.
        """
        tep = self.kiem_tra_tep(duong_dan)

        try:
            with xr.open_dataset(tep, engine="h5netcdf") as ds:
                df = ds.to_dataframe().reset_index()
        except (OSError, ValueError, RuntimeError) as exc:
            raise LoiDuLieu(
                f"Khong the doc tep ERA5 {tep}: {exc}"
            ) from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")

        return df[list(self._quy_tac.cot_su_dung)].copy()


class BoNapTinhMien(BoNapDuLieu):
    """Bo nap bang tra cuu tinh - vung - mien tu tep CSV."""

    def __init__(self, quy_tac: NapTinhMien) -> None:
        """Khoi tao bo nap bang tra cuu tinh - vung - mien.

        Tham so:
            quy_tac: cau hinh NapTinhMien doc tu cau_hinh.yaml.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        super().__init__("TinhMien")
        self._quy_tac = quy_tac

    def nap(self, duong_dan: str | Path) -> pd.DataFrame:
        """Doc tep tinh_mien.csv tho va kiem tra du cot can dung.

        Tham so:
            duong_dan: duong dan toi tep CSV bang tra cuu tinh - mien.

        Tra ve:
            Bang DataFrame chua du lieu tho cua cac cot su dung.

        Ngoai le:
            LoiDuLieu: khi tep khong ton tai, sai dinh dang, rong,
                sai bang ma hoac khong doc duoc.
            LoiThieuCot: khi tep thieu mot hoac nhieu cot can dung.
        """
        tep = self.kiem_tra_tep(duong_dan)

        try:
            df = pd.read_csv(
                tep,
                encoding="utf-8-sig",
                dtype=str,
                keep_default_na=False,
            )
        except (
            OSError,
            UnicodeDecodeError,
            pd.errors.ParserError,
            pd.errors.EmptyDataError,
        ) as exc:
            raise LoiDuLieu(f"Khong the doc tep {tep}: {exc}") from exc

        self.kiem_tra_cot(df, self._quy_tac.cot_su_dung)
        if df.empty:
            raise LoiDuLieu(f"Bang du lieu rong: {tep}")

        return df[list(self._quy_tac.cot_su_dung)].copy()


class BoTaiERA5:
    """Quan ly bo dem du lieu ERA5 trong data/raw/ va tai qua CDS API khi thieu."""

    def __init__(self, quy_tac: TaiApiERA5) -> None:
        """Khoi tao bo tai ERA5 tu cau hinh tai_api.

        Tham so:
            quy_tac: doi tuong TaiApiERA5 chua thong tin dataset va cac giai doan.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        self._quy_tac = quy_tac

    @property
    def quy_tac(self) -> TaiApiERA5:
        """Tra ve cau hinh tai API ERA5 dang ap dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong TaiApiERA5.

        Ngoai le:
            Khong co.
        """
        return self._quy_tac

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien gon cua bo tai ERA5.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien ten dataset va so giai doan tai.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoTaiERA5(dataset={self._quy_tac.dataset!r}, "
            f"so_giai_doan={len(self._quy_tac.cac_giai_doan)})"
        )

    def dam_bao_du_lieu(self, thu_muc_goc: Path | None = None) -> list[Path]:
        """Kiem tra bo dem trong data/raw/ va chi tai qua CDS API neu thieu tep.

        Tham so:
            thu_muc_goc: thu muc goc de giai quyet duong dan tuong doi (tuy chon).

        Tra ve:
            Danh sach duong dan cac tep ERA5 san sang de nap.

        Ngoai le:
            LoiDuLieu: khi thieu tep bo dem ma khong co goi cdsapi hoac tai that bai.
        """
        ds_tep: list[Path] = []
        khung = self._quy_tac.khung_toa_do
        for gd in self._quy_tac.cac_giai_doan:
            tep = (
                thu_muc_goc / gd.tep_dich
                if thu_muc_goc is not None and not gd.tep_dich.is_absolute()
                else gd.tep_dich
            )
            if tep.is_file() and tep.stat().st_size > 0:
                logger.info("BoTaiERA5 | dung bo dem san co: %s", gd.tep_dich)
                ds_tep.append(tep)
                continue

            tep.parent.mkdir(parents=True, exist_ok=True)
            try:
                import cdsapi
            except ImportError as exc:
                raise LoiDuLieu(
                    f"Thieu tep bo dem '{gd.tep_dich}' va chua cai goi cdsapi."
                ) from exc

            yeu_cau = {
                "product_type": ["reanalysis"],
                "variable": [self._quy_tac.bien_phan_tich],
                "year": [str(gd.nam)],
                "month": [f"{m:02d}" for m in gd.thang],
                "day": [f"{d:02d}" for d in range(1, 32)],
                "time": [f"{h:02d}:00" for h in range(24)],
                "data_format": self._quy_tac.dinh_dang,
                "area": [khung.bac, khung.tay, khung.nam, khung.dong],
            }
            try:
                cdsapi.Client().retrieve(
                    self._quy_tac.dataset, yeu_cau, str(tep)
                )
            except Exception as exc:
                raise LoiDuLieu(
                    f"Khong the tai ERA5 nam {gd.nam} vao '{gd.tep_dich}': {exc}"
                ) from exc
            ds_tep.append(tep)
        return ds_tep


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tho tu tep (.nc, .txt hoac .csv) va tra ve DataFrame.

    Tham so:
        duong_dan: duong dan tuong doi toi tep du lieu tho can nap.

    Tra ve:
        Bang pandas.DataFrame chua du lieu tho cua cac cot su dung.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc tep cau_hinh.yaml.
        LoiDuLieu: khi tep khong ton tai, sai dinh dang hoac khong doc duoc.
        LoiThieuCot: khi tep thieu mot hoac nhieu cot su dung theo cau hinh.
    """
    tep = BoNapDuLieu.kiem_tra_tep(duong_dan)
    cfg = CauHinh.mac_dinh()

    match tep.suffix.lower():
        case ".nc":
            bo_nap: BoNapDuLieu = BoNapERA5(cfg.nap.era5)
        case ".txt":
            bo_nap = BoNapGeoNames(cfg.nap.geonames)
        case ".csv":
            bo_nap = BoNapTinhMien(cfg.nap.tinh_mien)
        case _:
            raise LoiDuLieu(
                f"Khong ho tro dinh dang tep {tep.suffix!r}: {tep}"
            )

    return bo_nap.nap(tep)