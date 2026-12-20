"""Diem vao dong lenh duy nhat cua du an phan tich dac trung phan bo mua.

Cach chay tu thu muc goc kho ma:
    python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
    python chay.py --giai-doan nap
    python chay.py --giai-doan lam-sach
    python chay.py --giai-doan phan-tich
    python chay.py --giai-doan bieu-do
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path
import platform
import random
import sys
import time

import numpy as np
import pandas as pd

GOC_DU_AN = Path(__file__).resolve().parent
THU_MUC_SRC = GOC_DU_AN / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from dac_trung_mua.bieu_do import BoVeBieuDo
from dac_trung_mua.cau_hinh import CauHinh
from dac_trung_mua.lam_sach import (
    BaoCaoLamSach,
    BoLamSachERA5,
    BoLamSachGeoNames,
)
from dac_trung_mua.lop_co_so import LoiDuAn, LoiDuLieu
from dac_trung_mua.nap import (
    BoNapERA5,
    BoNapGeoNames,
    BoNapTinhMien,
    BoTaiERA5,
)
from dac_trung_mua.phan_tich import BoHopNhat, BoPhanTich

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")

logger = logging.getLogger("dac_trung_mua.chay")


def _tu_goc(duong_dan: Path) -> Path:
    """Giai quyet duong dan tuong doi tinh tu thu muc goc du an."""
    return duong_dan if duong_dan.is_absolute() else GOC_DU_AN / duong_dan


def _sang_tuong_doi(duong_dan: Path) -> str:
    """Chuyen duong dan ve chuoi tuong doi POSIX so voi thu muc goc du an."""
    try:
        return duong_dan.resolve().relative_to(GOC_DU_AN.resolve()).as_posix()
    except ValueError:
        return duong_dan.as_posix()


def _thiet_lap_nhat_ky(tep_log: Path, ghi_moi: bool) -> None:
    """Cau hinh logging ghi chi tiet ra tep ket_qua/nhat_ky.log."""
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    for handler in list(root.handlers):
        handler.close()
        root.removeHandler(handler)
    bo_ghi = logging.FileHandler(
        tep_log,
        mode="w" if ghi_moi else "a",
        encoding="utf-8",
    )
    bo_ghi.setFormatter(
        logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )
    root.addHandler(bo_ghi)


def _tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Tao bo phan tich tham so dong lenh cho chay.py."""
    parser = argparse.ArgumentParser(
        description="Chay pipeline phan tich dac trung phan bo mua (Nhom 03)."
    )
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do hoac tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def _doc_pickle_kiem_tra(tep: Path, goi_y: str) -> pd.DataFrame:
    """Doc tep pickle trung gian, bao LoiDuLieu ro rang neu chua ton tai."""
    if not tep.is_file():
        raise LoiDuLieu(
            f"Chua co tep du lieu trung gian '{_sang_tuong_doi(tep)}'. "
            f"Hay chay truoc: python chay.py --giai-doan {goi_y}"
        )
    return pd.read_pickle(tep)


def _doc_json_neu_co(tep: Path) -> dict[str, object]:
    """Doc tep JSON neu ton tai, tra ve dict rong neu chua co."""
    if not tep.is_file():
        return {}
    return json.loads(tep.read_text(encoding="utf-8"))


def _ghi_json(tep: Path, noi_dung: dict[str, object]) -> Path:
    """Ghi dict ra tep JSON ma hoa UTF-8."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(
        json.dumps(noi_dung, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return tep


def chay_nap(
    cfg: CauHinh,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Thuc hien giai doan 1: nap 3 nguon du lieu tho tu data/raw va data/external.

    Tham so:
        cfg: doi tuong CauHinh da doc tu YAML.

    Tra ve:
        Bo ba DataFrame (era5_tho, geonames_tho, tinh_mien_tho).

    Ngoai le:
        LoiDuLieu: khi thieu tep hoac tep du lieu rong/hong.
        LoiThieuCot: khi tep thieu cot su dung.
    """
    t0 = time.perf_counter()
    logger.info("Bat dau giai doan [nap]")

    if cfg.nap.era5.tai_api is not None:
        BoTaiERA5(cfg.nap.era5.tai_api).dam_bao_du_lieu(GOC_DU_AN)

    ds_era5 = [_tu_goc(p) for p in cfg.duong_dan.era5_tho]
    era5_tho = BoNapERA5(cfg.nap.era5).nap_nhieu(ds_era5)
    gn_tho = BoNapGeoNames(cfg.nap.geonames).nap(
        _tu_goc(cfg.duong_dan.geonames_tho)
    )
    tm_tho = BoNapTinhMien(cfg.nap.tinh_mien).nap(
        _tu_goc(cfg.duong_dan.bang_tra_cuu_mien)
    )

    so_dong_tho = int(len(era5_tho) + len(gn_tho))
    thong_tin_nap: dict[str, object] = {
        "so_dong_era5_tho": int(len(era5_tho)),
        "so_dong_geonames_tho": int(len(gn_tho)),
        "so_dong_tinh_mien": int(len(tm_tho)),
        "so_dong_tho": so_dong_tho,
    }
    _ghi_json(
        _tu_goc(cfg.duong_dan.thu_muc_interim / "thong_tin_nap.json"),
        thong_tin_nap,
    )

    logger.info(
        "Hoan tat [nap] trong %.2fs | ERA5=%d, GeoNames=%d, TinhMien=%d",
        time.perf_counter() - t0,
        len(era5_tho),
        len(gn_tho),
        len(tm_tho),
    )
    print("[xong] nap")
    return era5_tho, gn_tho, tm_tho


def chay_lam_sach(
    cfg: CauHinh,
    era5_tho: pd.DataFrame | None = None,
    gn_tho: pd.DataFrame | None = None,
    tm_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, int], int]:
    """Thuc hien giai doan 2: lam sach ERA5, GeoNames va luu ket qua trung gian.

    Tham so:
        cfg: doi tuong CauHinh da doc tu YAML.
        era5_tho: bang ERA5 tho (neu None se nap lai tu data/raw).
        gn_tho: bang GeoNames tho (neu None se nap lai tu data/raw).
        tm_tho: bang tinh_mien (neu None se nap lai tu data/external).

    Tra ve:
        Bo nam (era5_sach, gn_sach, tm_tho, thong_ke_lam_sach, so_dong_tho).

    Ngoai le:
        LoiDuLieu: khi bang dau vao rong hoac cot toan thieu.
        LoiThieuCot: khi thieu cot su dung.
    """
    t0 = time.perf_counter()
    logger.info("Bat dau giai doan [lam-sach]")

    if era5_tho is None:
        ds_era5 = [_tu_goc(p) for p in cfg.duong_dan.era5_tho]
        era5_tho = BoNapERA5(cfg.nap.era5).nap_nhieu(ds_era5)
    if gn_tho is None:
        gn_tho = BoNapGeoNames(cfg.nap.geonames).nap(
            _tu_goc(cfg.duong_dan.geonames_tho)
        )
    if tm_tho is None:
        tm_tho = BoNapTinhMien(cfg.nap.tinh_mien).nap(
            _tu_goc(cfg.duong_dan.bang_tra_cuu_mien)
        )

    so_dong_tho = int(len(era5_tho) + len(gn_tho))

    bo_era5 = BoLamSachERA5(cfg.lam_sach.era5, cfg.nap.era5.cot_su_dung)
    era5_sach = bo_era5.thuc_hien(era5_tho)
    tk_era5 = BaoCaoLamSach(era5_tho, era5_sach, bo_era5).thanh_dict()

    bo_gn = BoLamSachGeoNames(
        cfg.lam_sach.geonames, cfg.nap.geonames.cot_su_dung
    )
    gn_sach = bo_gn.thuc_hien(gn_tho)
    tk_gn = BaoCaoLamSach(gn_tho, gn_sach, bo_gn).thanh_dict()

    thong_ke_gop = {
        khoa: int(tk_era5[khoa] + tk_gn[khoa])
        for khoa in (
            "gia_tri_thieu",
            "ban_ghi_trung",
            "kieu_sai",
            "danh_muc_chuan_hoa",
        )
    }

    thu_muc_interim = _tu_goc(cfg.duong_dan.thu_muc_interim)
    thu_muc_interim.mkdir(parents=True, exist_ok=True)
    era5_sach.to_pickle(thu_muc_interim / "era5_sach.pkl")
    gn_sach.to_pickle(thu_muc_interim / "geonames_sach.pkl")
    tm_tho.to_pickle(thu_muc_interim / "tinh_mien_sach.pkl")
    _ghi_json(
        thu_muc_interim / "thong_ke_lam_sach.json",
        {
            "so_dong_tho": so_dong_tho,
            "thong_ke_lam_sach": thong_ke_gop,
            "chi_tiet": {"era5": tk_era5, "geonames": tk_gn},
        },
    )

    logger.info(
        "Hoan tat [lam-sach] trong %.2fs | ERA5=%d->%d, GeoNames=%d->%d | %s",
        time.perf_counter() - t0,
        len(era5_tho),
        len(era5_sach),
        len(gn_tho),
        len(gn_sach),
        thong_ke_gop,
    )
    print("[xong] lam-sach")
    return era5_sach, gn_sach, tm_tho, thong_ke_gop, so_dong_tho


def chay_phan_tich(
    cfg: CauHinh,
    era5_sach: pd.DataFrame | None = None,
    gn_sach: pd.DataFrame | None = None,
    tm_tho: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, object], list[Path]]:
    """Thuc hien giai doan 3: hop nhat 3 nguon, tong hop bang va tra loi cau hoi.

    Tham so:
        cfg: doi tuong CauHinh da doc tu YAML.
        era5_sach: bang ERA5 da lam sach (neu None se doc tu data/interim).
        gn_sach: bang GeoNames da lam sach (neu None se doc tu data/interim).
        tm_tho: bang tinh_mien (neu None se doc tu data/interim hoac external).

    Tra ve:
        Bo ba (df_hop_nhat, ket_qua_cau_hoi, danh_sach_tep_bang).

    Ngoai le:
        LoiDuLieu: khi thieu du lieu trung gian hoac ket qua hop nhat rong.
        LoiThieuCot: khi thieu cot bat buoc.
    """
    t0 = time.perf_counter()
    logger.info("Bat dau giai doan [phan-tich]")

    thu_muc_interim = _tu_goc(cfg.duong_dan.thu_muc_interim)
    if era5_sach is None:
        era5_sach = _doc_pickle_kiem_tra(
            thu_muc_interim / "era5_sach.pkl", "lam-sach"
        )
    if gn_sach is None:
        gn_sach = _doc_pickle_kiem_tra(
            thu_muc_interim / "geonames_sach.pkl", "lam-sach"
        )
    if tm_tho is None:
        tep_tm = thu_muc_interim / "tinh_mien_sach.pkl"
        if tep_tm.is_file():
            tm_tho = pd.read_pickle(tep_tm)
        else:
            tm_tho = BoNapTinhMien(cfg.nap.tinh_mien).nap(
                _tu_goc(cfg.duong_dan.bang_tra_cuu_mien)
            )

    df_hop_nhat = BoHopNhat(cfg.phan_tich).hop_nhat(
        era5_sach, gn_sach, tm_tho
    )

    thu_muc_proc = _tu_goc(cfg.duong_dan.thu_muc_processed)
    thu_muc_proc.mkdir(parents=True, exist_ok=True)
    df_hop_nhat.to_pickle(thu_muc_proc / "du_lieu_hop_nhat.pkl")

    bo_pt = BoPhanTich(cfg.phan_tich)
    thu_muc_bang = _tu_goc(cfg.duong_dan.thu_muc_bang)
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    b1 = bo_pt.tong_hop(df_hop_nhat, ["mien", "gio"])
    b2 = bo_pt.tong_hop(df_hop_nhat, ["mien", "khung_gio"])
    b3 = bo_pt.tong_hop(df_hop_nhat, ["khung_gio"])

    ds_bang = [
        thu_muc_bang / "b1_tong_hop_theo_mien_va_gio.csv",
        thu_muc_bang / "b2_tong_hop_theo_mien_va_khung_gio.csv",
        thu_muc_bang / "b3_tong_hop_theo_khung_gio.csv",
    ]
    b1.to_csv(ds_bang[0], index=False)
    b2.to_csv(ds_bang[1], index=False)
    b3.to_csv(ds_bang[2], index=False)

    ket_qua = bo_pt.tra_loi_cau_hoi(df_hop_nhat)
    _ghi_json(
        thu_muc_proc / "ket_qua_phan_tich.json",
        {
            "so_dong_sach": int(len(df_hop_nhat)),
            "ket_qua": ket_qua,
            "bang": [_sang_tuong_doi(p) for p in ds_bang],
        },
    )

    logger.info(
        "Hoan tat [phan-tich] trong %.2fs | so_dong_sach=%d | bang=%d",
        time.perf_counter() - t0,
        len(df_hop_nhat),
        len(ds_bang),
    )
    print("[xong] phan-tich")
    return df_hop_nhat, ket_qua, ds_bang


def chay_bieu_do(
    cfg: CauHinh,
    df_hop_nhat: pd.DataFrame | None = None,
) -> list[Path]:
    """Thuc hien giai doan 4: ve 5 bieu do chinh thuc ra ket_qua/hinh/.

    Tham so:
        cfg: doi tuong CauHinh da doc tu YAML.
        df_hop_nhat: bang du lieu da hop nhat (neu None se doc tu data/processed).

    Tra ve:
        Danh sach duong dan cac tep PNG da luu.

    Ngoai le:
        LoiDuLieu: khi thieu du lieu da xu ly hoac bang rong.
        LoiThieuCot: khi thieu cot bat buoc de ve bieu do.
    """
    t0 = time.perf_counter()
    logger.info("Bat dau giai doan [bieu-do]")

    if df_hop_nhat is None:
        df_hop_nhat = _doc_pickle_kiem_tra(
            _tu_goc(cfg.duong_dan.thu_muc_processed / "du_lieu_hop_nhat.pkl"), "phan-tich"
        )

    bo_pt = BoPhanTich(cfg.phan_tich)
    bo_ve = BoVeBieuDo(cfg.bieu_do, bo_pt)
    ds_hinh = bo_ve.ve_tat_ca(df_hop_nhat, _tu_goc(cfg.duong_dan.thu_muc_hinh))

    logger.info(
        "Hoan tat [bieu-do] trong %.2fs | hinh=%d",
        time.perf_counter() - t0,
        len(ds_hinh),
    )
    print("[xong] bieu-do")
    return ds_hinh


def ghi_tom_tat(
    cfg: CauHinh,
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke_ls: dict[str, int],
    ket_qua: dict[str, object],
    ds_hinh: list[Path],
    ds_bang: list[Path],
    thoi_gian_giay: float,
) -> Path:
    """Ghi tep ket_qua/tom_tat.json theo dung luoc do muc 5.4.

    Tham so:
        cfg: doi tuong CauHinh cua du an.
        so_dong_tho: tong so dong du lieu tho da nap.
        so_dong_sach: so dong bang du lieu sach sau hop nhat.
        thong_ke_ls: tu dien 4 khoa thong ke lam sach.
        ket_qua: tu dien chi so tra loi cau hoi phan tich.
        ds_hinh: danh sach duong dan cac tep bieu do PNG.
        ds_bang: danh sach duong dan cac tep bang CSV.
        thoi_gian_giay: tong thoi gian chay tinh bang giay.

    Tra ve:
        Duong dan tep tom_tat.json da ghi.

    Ngoai le:
        OSError: khi khong ghi duoc tep ra dia.
    """
    nguon_du_lieu: list[dict[str, str]] = [
        {
            "ten": f"ERA5 {p.stem}",
            "loai": "netcdf",
            "duong_dan": p.as_posix(),
        }
        for p in cfg.duong_dan.era5_tho
    ]
    nguon_du_lieu.append(
        {
            "ten": "GeoNames Vietnam",
            "loai": "tsv",
            "duong_dan": cfg.duong_dan.geonames_tho.as_posix(),
        }
    )
    nguon_du_lieu.append(
        {
            "ten": "Bang tra cuu tinh mien",
            "loai": "csv",
            "duong_dan": cfg.duong_dan.bang_tra_cuu_mien.as_posix(),
        }
    )

    noi_dung: dict[str, object] = {
        "nhom": cfg.du_an.nhom,
        "thanh_vien": list(cfg.du_an.thanh_vien),
        "cau_hoi": cfg.du_an.cau_hoi,
        "nguon_du_lieu": nguon_du_lieu,
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": thong_ke_ls,
        "ket_qua": ket_qua,
        "hinh": [_sang_tuong_doi(p) for p in ds_hinh],
        "bang": [_sang_tuong_doi(p) for p in ds_bang],
        "seed": int(cfg.du_an.seed),
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_giay), 2),
    }
    tep_tom_tat = _tu_goc(cfg.duong_dan.tom_tat_json)
    _ghi_json(tep_tom_tat, noi_dung)
    logger.info("Da ghi tom tat ket qua tai %s", _sang_tuong_doi(tep_tom_tat))
    return tep_tom_tat


def main(argv: list[str] | None = None) -> int:
    """Ham dieu phoi chinh cho dong lenh chay.py.

    Tham so:
        argv: danh sach tham so dong lenh (None de doc tu sys.argv).

    Tra ve:
        Ma thoat 0 neu thanh cong, khac 0 neu co loi.

    Ngoai le:
        Khong de ngoai le tran ra ngoai duoi dang truy vet.
    """
    t0 = time.perf_counter()
    parser = _tao_bo_phan_tich_tham_so()
    args = parser.parse_args(argv)

    try:
        tep_cau_hinh = _tu_goc(Path(args.cau_hinh))
        cfg = CauHinh.tu_yaml(tep_cau_hinh)
        random.seed(cfg.du_an.seed)
        np.random.seed(cfg.du_an.seed)

        _thiet_lap_nhat_ky(
            _tu_goc(cfg.duong_dan.nhat_ky_log),
            ghi_moi=(args.giai_doan == "tat-ca"),
        )
        logger.info(
            "Khoi dong pipeline | giai_doan=%s | cau_hinh=%s | seed=%d",
            args.giai_doan,
            args.cau_hinh,
            cfg.du_an.seed,
        )

        if args.giai_doan == "nap":
            chay_nap(cfg)
        elif args.giai_doan == "lam-sach":
            chay_lam_sach(cfg)
        elif args.giai_doan == "phan-tich":
            chay_phan_tich(cfg)
        elif args.giai_doan == "bieu-do":
            ds_hinh = chay_bieu_do(cfg)
            tk_json = _doc_json_neu_co(
                _tu_goc(cfg.duong_dan.thu_muc_interim / "thong_ke_lam_sach.json")
            )
            pt_json = _doc_json_neu_co(
                _tu_goc(cfg.duong_dan.thu_muc_processed / "ket_qua_phan_tich.json")
            )
            if tk_json and pt_json:
                ghi_tom_tat(
                    cfg=cfg,
                    so_dong_tho=int(tk_json["so_dong_tho"]),
                    so_dong_sach=int(pt_json["so_dong_sach"]),
                    thong_ke_ls=dict(tk_json["thong_ke_lam_sach"]),
                    ket_qua=dict(pt_json["ket_qua"]),
                    ds_hinh=ds_hinh,
                    ds_bang=[_tu_goc(Path(p)) for p in pt_json["bang"]],
                    thoi_gian_giay=time.perf_counter() - t0,
                )
        elif args.giai_doan == "tat-ca":
            era5_tho, gn_tho, tm_tho = chay_nap(cfg)
            era5_sach, gn_sach, tm_tho, tk_ls, so_dong_tho = chay_lam_sach(
                cfg, era5_tho, gn_tho, tm_tho
            )
            df_hop_nhat, ket_qua, ds_bang = chay_phan_tich(
                cfg, era5_sach, gn_sach, tm_tho
            )
            ds_hinh = chay_bieu_do(cfg, df_hop_nhat)
            ghi_tom_tat(
                cfg=cfg,
                so_dong_tho=so_dong_tho,
                so_dong_sach=len(df_hop_nhat),
                thong_ke_ls=tk_ls,
                ket_qua=ket_qua,
                ds_hinh=ds_hinh,
                ds_bang=ds_bang,
                thoi_gian_giay=time.perf_counter() - t0,
            )

        logger.info("Ket thuc thanh cong trong %.2fs", time.perf_counter() - t0)
        return 0
    except (LoiDuAn, OSError, ValueError) as exc:
        logger.error("Loi khi chay giai doan '%s': %s", args.giai_doan, exc)
        print(f"Loi ({args.giai_doan}): {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.error("Loi ngoai du kien o giai doan '%s': %s", args.giai_doan, exc)
        print(f"Loi khong xac dinh ({args.giai_doan}): {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
