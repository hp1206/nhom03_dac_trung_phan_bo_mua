"""Doc, kiem tra va dong goi tham so tu tep cau_hinh.yaml."""

from dataclasses import dataclass
from pathlib import Path

import yaml

from .lop_co_so import LoiCauHinh


def _lay(raw: object, khoa: str, muc: str) -> object:
    """Lay gia tri theo khoa trong dict va bao LoiCauHinh neu thieu."""
    if not isinstance(raw, dict) or khoa not in raw:
        raise LoiCauHinh(f"Thieu khoa '{khoa}' trong muc '{muc}'.")
    return raw[khoa]


def _kt_chuoi(gia_tri: object, ten: str) -> str:
    """Kiem tra gia tri la chuoi khong rong."""
    if not isinstance(gia_tri, str) or not gia_tri.strip():
        raise LoiCauHinh(f"'{ten}' phai la chuoi khong rong.")
    return gia_tri.strip()


def _kt_so_nguyen(gia_tri: object, ten: str) -> int:
    """Kiem tra gia tri la so nguyen thuc su (bool khong duoc xem la so nguyen)."""
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, int):
        raise LoiCauHinh(f"'{ten}' phai la so nguyen, gia tri hien tai: {gia_tri!r}.")
    return gia_tri


def _kt_so_thuc(gia_tri: object, ten: str) -> float:
    """Kiem tra gia tri la so thuc hoac so nguyen (loai tru kieu bool)."""
    if isinstance(gia_tri, bool) or not isinstance(gia_tri, (int, float)):
        raise LoiCauHinh(f"'{ten}' phai la so, gia tri hien tai: {gia_tri!r}.")
    return float(gia_tri)


def _kt_duong_dan(gia_tri: object, ten: str) -> Path:
    """Chuyen chuoi sang Path va bao LoiCauHinh neu khong phai duong dan tuong doi."""
    p = Path(_kt_chuoi(gia_tri, ten))
    if p.is_absolute():
        raise LoiCauHinh(f"'{ten}' khong duoc la duong dan tuyet doi: {p}")
    return p


def _kt_tuple_chuoi(gia_tri: object, ten: str) -> tuple[str, ...]:
    """Kiem tra danh sach chuoi khong rong va chuyen thanh tuple."""
    if not isinstance(gia_tri, list) or not gia_tri:
        raise LoiCauHinh(f"'{ten}' phai la danh sach khong rong.")
    return tuple(_kt_chuoi(x, f"{ten}[]") for x in gia_tri)


def _kt_tap_con_cot(
    cot_su_dung: tuple[str, ...],
    danh_sach_cot: tuple[str, ...],
    muc: str,
) -> None:
    """Kiem tra moi cot trong cot_su_dung deu phai nam trong danh_sach_cot."""
    cot_la = [c for c in cot_su_dung if c not in danh_sach_cot]
    if cot_la:
        raise LoiCauHinh(
            f"Cot su dung khong co trong danh_sach_cot cua '{muc}': "
            f"{', '.join(cot_la)}"
        )


# Du an


@dataclass(frozen=True)
class DuAn:
    """Thong tin nhom, cau hoi phan tich va seed tai lap."""

    nhom: str
    thanh_vien: tuple[str, ...]
    cau_hoi: str
    seed: int

    def __post_init__(self) -> None:
        if self.seed < 0:
            raise LoiCauHinh("'du_an.seed' phai >= 0.")

    @classmethod
    def tu_dict(cls, raw: object) -> "DuAn":
        """Tao doi tuong DuAn tu dict doc trong YAML.

        Tham so:
            raw: tu dien du lieu cua muc du_an.

        Tra ve:
            Doi tuong DuAn da qua kiem tra.

        Ngoai le:
            LoiCauHinh: khi thieu khoa hoac gia tri khong hop le.
        """
        return cls(
            nhom=_kt_chuoi(_lay(raw, "nhom", "du_an"), "nhom"),
            thanh_vien=_kt_tuple_chuoi(
                _lay(raw, "thanh_vien", "du_an"), "thanh_vien"
            ),
            cau_hoi=_kt_chuoi(_lay(raw, "cau_hoi", "du_an"), "cau_hoi"),
            seed=_kt_so_nguyen(_lay(raw, "seed", "du_an"), "seed"),
        )


# Duong dan


@dataclass(frozen=True)
class DuongDan:
    """Tap hop duong dan dau vao va ket qua cua du an."""

    era5_tho: tuple[Path, ...]
    geonames_tho: Path
    bang_tra_cuu_mien: Path
    thu_muc_interim: Path
    thu_muc_processed: Path
    thu_muc_ket_qua: Path
    thu_muc_hinh: Path
    thu_muc_bang: Path
    tom_tat_json: Path
    nhat_ky_log: Path

    @classmethod
    def tu_dict(cls, raw: object) -> "DuongDan":
        """Tao doi tuong DuongDan va kiem tra moi duong dan deu tuong doi.

        Tham so:
            raw: tu dien du lieu cua muc duong_dan.

        Tra ve:
            Doi tuong DuongDan da chuan hoa sang Path.

        Ngoai le:
            LoiCauHinh: khi thieu duong dan hoac dung duong dan tuyet doi.
        """
        ds_era5 = _lay(raw, "era5_tho", "duong_dan")
        if not isinstance(ds_era5, list) or not ds_era5:
            raise LoiCauHinh("'duong_dan.era5_tho' phai la danh sach khong rong.")
        return cls(
            era5_tho=tuple(_kt_duong_dan(p, "era5_tho") for p in ds_era5),
            geonames_tho=_kt_duong_dan(
                _lay(raw, "geonames_tho", "duong_dan"), "geonames_tho"
            ),
            bang_tra_cuu_mien=_kt_duong_dan(
                _lay(raw, "bang_tra_cuu_mien", "duong_dan"), "bang_tra_cuu_mien"
            ),
            thu_muc_interim=_kt_duong_dan(
                _lay(raw, "thu_muc_interim", "duong_dan"), "thu_muc_interim"
            ),
            thu_muc_processed=_kt_duong_dan(
                _lay(raw, "thu_muc_processed", "duong_dan"), "thu_muc_processed"
            ),
            thu_muc_ket_qua=_kt_duong_dan(
                _lay(raw, "thu_muc_ket_qua", "duong_dan"), "thu_muc_ket_qua"
            ),
            thu_muc_hinh=_kt_duong_dan(
                _lay(raw, "thu_muc_hinh", "duong_dan"), "thu_muc_hinh"
            ),
            thu_muc_bang=_kt_duong_dan(
                _lay(raw, "thu_muc_bang", "duong_dan"), "thu_muc_bang"
            ),
            tom_tat_json=_kt_duong_dan(
                _lay(raw, "tom_tat_json", "duong_dan"), "tom_tat_json"
            ),
            nhat_ky_log=_kt_duong_dan(
                _lay(raw, "nhat_ky_log", "duong_dan"), "nhat_ky_log"
            ),
        )


# Napsai kinh do 


@dataclass(frozen=True)
class KhungToaDoERA5:
    """Khung toa do [bac, tay, nam, dong] dung khi goi API ERA5."""

    bac: float
    tay: float
    nam: float
    dong: float

    def __post_init__(self) -> None:
        if not (-90 <= self.nam < self.bac <= 90):
            raise LoiCauHinh("Sai vi do trong khung_toa_do (-90 <= nam < bac <= 90).")
        if not (-180 <= self.tay < self.dong <= 180):
            raise LoiCauHinh("Sai kinh do trong khung_toa_do (-180 <= tay < dong <= 180).")

    @classmethod
    def tu_dict(cls, raw: object) -> "KhungToaDoERA5":
        """Tao KhungToaDoERA5 tu dict.

        Tham so:
            raw: tu dien chua bon khoa bac, tay, nam, dong.

        Tra ve:
            Doi tuong KhungToaDoERA5 hop le.

        Ngoai le:
            LoiCauHinh: khi toa do thieu hoac nam ngoai mien hop le.
        """
        return cls(
            bac=_kt_so_thuc(_lay(raw, "bac", "khung_toa_do"), "bac"),
            tay=_kt_so_thuc(_lay(raw, "tay", "khung_toa_do"), "tay"),
            nam=_kt_so_thuc(_lay(raw, "nam", "khung_toa_do"), "nam"),
            dong=_kt_so_thuc(_lay(raw, "dong", "khung_toa_do"), "dong"),
        )


@dataclass(frozen=True)
class CacGiaiDoanERA5:
    """Mot yeu cau tai theo nam/thang va tep dich tuong ung."""

    nam: int
    thang: tuple[int, ...]
    tep_dich: Path

    def __post_init__(self) -> None:
        if self.nam < 1940:
            raise LoiCauHinh(f"Nam tai ERA5 khong hop le: {self.nam}")
        if not self.thang or any(not 1 <= m <= 12 for m in self.thang):
            raise LoiCauHinh(f"Danh sach thang khong hop le: {self.thang}")

    @classmethod
    def tu_dict(cls, raw: object) -> "CacGiaiDoanERA5":
        """Tao CacGiaiDoanERA5 tu dict.

        Tham so:
            raw: tu dien chua nam, thang, tep_dich.

        Tra ve:
            Doi tuong CacGiaiDoanERA5 hop le.

        Ngoai le:
            LoiCauHinh: khi tham so nam, thang hoac tep_dich sai.
        """
        ds_thang = _lay(raw, "thang", "cac_giai_doan")
        if not isinstance(ds_thang, list):
            raise LoiCauHinh("'thang' trong cac_giai_doan phai la danh sach.")
        return cls(
            nam=_kt_so_nguyen(_lay(raw, "nam", "cac_giai_doan"), "nam"),
            thang=tuple(_kt_so_nguyen(m, "thang[]") for m in ds_thang),
            tep_dich=_kt_duong_dan(
                _lay(raw, "tep_dich", "cac_giai_doan"), "tep_dich"
            ),
        )


@dataclass(frozen=True)
class TaiApiERA5:
    """Tham so goi CDS API tai du lieu ERA5 lan dau."""

    dataset: str
    bien_phan_tich: str
    dinh_dang: str
    khung_toa_do: KhungToaDoERA5
    cac_giai_doan: tuple[CacGiaiDoanERA5, ...]

    @classmethod
    def tu_dict(cls, raw: object) -> "TaiApiERA5":
        """Tao TaiApiERA5 tu dict.

        Tham so:
            raw: tu dien cau hinh tai_api.

        Tra ve:
            Doi tuong TaiApiERA5 hop le.

        Ngoai le:
            LoiCauHinh: khi thieu khoa hoac danh sach giai doan rong.
        """
        ds_giai_doan = _lay(raw, "cac_giai_doan", "tai_api")
        if not isinstance(ds_giai_doan, list) or not ds_giai_doan:
            raise LoiCauHinh("'tai_api.cac_giai_doan' phai la danh sach.")
        return cls(
            dataset=_kt_chuoi(_lay(raw, "dataset", "tai_api"), "dataset"),
            bien_phan_tich=_kt_chuoi(
                _lay(raw, "bien_phan_tich", "tai_api"), "bien_phan_tich"
            ),
            dinh_dang=_kt_chuoi(_lay(raw, "dinh_dang", "tai_api"), "dinh_dang"),
            khung_toa_do=KhungToaDoERA5.tu_dict(
                _lay(raw, "khung_toa_do", "tai_api")
            ),
            cac_giai_doan=tuple(CacGiaiDoanERA5.tu_dict(g) for g in ds_giai_doan),
        )


@dataclass(frozen=True)
class NapERA5:
    """Cau hinh nap cho nguon du lieu ERA5."""

    bien_phan_tich: str
    danh_sach_cot: tuple[str, ...]
    cot_su_dung: tuple[str, ...]
    tai_api: TaiApiERA5 | None = None

    def __post_init__(self) -> None:
        _kt_tap_con_cot(self.cot_su_dung, self.danh_sach_cot, "nap.era5")
        if self.bien_phan_tich not in self.cot_su_dung:
            raise LoiCauHinh(
                f"'{self.bien_phan_tich}' phai nam trong nap.era5.cot_su_dung."
            )

    @classmethod
    def tu_dict(cls, raw: object) -> "NapERA5":
        """Tao NapERA5 tu dict.

        Tham so:
            raw: tu dien cau hinh nap.era5.

        Tra ve:
            Doi tuong NapERA5 hop le.

        Ngoai le:
            LoiCauHinh: khi thieu khoa hoac cot_su_dung khong khop.
        """
        raw_api = raw.get("tai_api") if isinstance(raw, dict) else None
        return cls(
            bien_phan_tich=_kt_chuoi(
                _lay(raw, "bien_phan_tich", "nap.era5"), "bien_phan_tich"
            ),
            danh_sach_cot=_kt_tuple_chuoi(
                _lay(raw, "danh_sach_cot", "nap.era5"), "nap.era5.danh_sach_cot"
            ),
            cot_su_dung=_kt_tuple_chuoi(
                _lay(raw, "cot_su_dung", "nap.era5"), "nap.era5.cot_su_dung"
            ),
            tai_api=TaiApiERA5.tu_dict(raw_api) if raw_api is not None else None,
        )


@dataclass(frozen=True)
class NapGeoNames:
    """Cau hinh nap cho nguon GeoNames (VN.txt khong tieu de)."""

    danh_sach_cot: tuple[str, ...]
    cot_su_dung: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.cot_su_dung:
            _kt_tap_con_cot(
                self.cot_su_dung, self.danh_sach_cot, "nap.geonames"
            )

    @classmethod
    def tu_dict(cls, raw: object) -> "NapGeoNames":
        """Tao NapGeoNames tu dict.

        Tham so:
            raw: tu dien cau hinh nap.geonames.

        Tra ve:
            Doi tuong NapGeoNames hop le.

        Ngoai le:
            LoiCauHinh: khi danh_sach_cot thieu hoac cot_su_dung sai.
        """
        return cls(
            danh_sach_cot=_kt_tuple_chuoi(
                _lay(raw, "danh_sach_cot", "nap.geonames"), "nap.geonames.danh_sach_cot"
            ),
            cot_su_dung=_kt_tuple_chuoi(
                _lay(raw, "cot_su_dung", "nap.geonames"), "nap.geonames.cot_su_dung"
            ),
        )


@dataclass(frozen=True)
class NapTinhMien:
    """Cau hinh nap cho bang tra cuu tinh_mien.csv."""

    danh_sach_cot: tuple[str, ...]
    cot_su_dung: tuple[str, ...]

    def __post_init__(self) -> None:
        _kt_tap_con_cot(self.cot_su_dung, self.danh_sach_cot, "nap.tinh_mien")

    @classmethod
    def tu_dict(cls, raw: object) -> "NapTinhMien":
        """Tao NapTinhMien tu dict.

        Tham so:
            raw: tu dien cau hinh nap.tinh_mien.

        Tra ve:
            Doi tuong NapTinhMien hop le.

        Ngoai le:
            LoiCauHinh: khi thieu danh_sach_cot hoac cot_su_dung sai.
        """
        return cls(
            danh_sach_cot=_kt_tuple_chuoi(
                _lay(raw, "danh_sach_cot", "nap.tinh_mien"),
                "nap.tinh_mien.danh_sach_cot",
            ),
            cot_su_dung=_kt_tuple_chuoi(
                _lay(raw, "cot_su_dung", "nap.tinh_mien"),
                "nap.tinh_mien.cot_su_dung",
            ),
        )


@dataclass(frozen=True)
class CauHinhNap:
    """Gom cau hinh nap cho ca ba nguon du lieu."""

    era5: NapERA5
    geonames: NapGeoNames
    tinh_mien: NapTinhMien

    @classmethod
    def tu_dict(cls, raw: object) -> "CauHinhNap":
        """Tao CauHinhNap tu dict.

        Tham so:
            raw: tu dien cau hinh muc nap.

        Tra ve:
            Doi tuong CauHinhNap gom ba nguon du lieu.

        Ngoai le:
            LoiCauHinh: khi thieu mot trong ba nguon era5, geonames, tinh_mien.
        """
        return cls(
            era5=NapERA5.tu_dict(_lay(raw, "era5", "nap")),
            geonames=NapGeoNames.tu_dict(_lay(raw, "geonames", "nap")),
            tinh_mien=NapTinhMien.tu_dict(_lay(raw, "tinh_mien", "nap")),
        )


# Lam sach


def _kt_dict_chuoi(gia_tri: object, ten: str) -> dict[str, str]:
    """Kiem tra tu dien anh xa chuoi sang chuoi."""
    if not isinstance(gia_tri, dict):
        raise LoiCauHinh(f"'{ten}' phai la tu dien anh xa chuoi -> chuoi.")
    return {
        _kt_chuoi(k, f"{ten}[key]"): _kt_chuoi(v, f"{ten}[{k!r}]")
        for k, v in gia_tri.items()
    }


@dataclass(frozen=True)
class LamSachERA5:
    """Quy tac lam sach va quy doi cho ERA5."""

    ma_expver_chinh_thuc: tuple[str, ...]
    he_so_doi_don_vi: float
    nguong_am_nho: float
    gia_tri_toi_thieu: float
    gia_tri_toi_da: float
    mui_gio_bu: int

    def __post_init__(self) -> None:
        if self.he_so_doi_don_vi <= 0:
            raise LoiCauHinh("'lam_sach.era5.he_so_doi_don_vi' phai > 0.")
        if self.nguong_am_nho > 0:
            raise LoiCauHinh("'lam_sach.era5.nguong_am_nho' phai <= 0.")
        if self.gia_tri_toi_da <= self.gia_tri_toi_thieu:
            raise LoiCauHinh(
                "'gia_tri_toi_da' phai lon hon 'gia_tri_toi_thieu'."
            )
        if not -12 <= self.mui_gio_bu <= 14:
            raise LoiCauHinh(
                "'lam_sach.era5.mui_gio_bu' phai nam trong khoang [-12, 14]."
            )

    @classmethod
    def tu_dict(cls, raw: object) -> "LamSachERA5":
        """Tao LamSachERA5 tu dict.

        Tham so:
            raw: tu dien cau hinh lam_sach.era5.

        Tra ve:
            Doi tuong LamSachERA5 hop le.

        Ngoai le:
            LoiCauHinh: khi cac nguong hoac mui gio khong hop le.
        """
        return cls(
            ma_expver_chinh_thuc=_kt_tuple_chuoi(
                _lay(raw, "ma_expver_chinh_thuc", "lam_sach.era5"),
                "ma_expver_chinh_thuc",
            ),
            he_so_doi_don_vi=_kt_so_thuc(
                _lay(raw, "he_so_doi_don_vi", "lam_sach.era5"),
                "he_so_doi_don_vi",
            ),
            nguong_am_nho=_kt_so_thuc(
                _lay(raw, "nguong_am_nho", "lam_sach.era5"),
                "nguong_am_nho",
            ),
            gia_tri_toi_thieu=_kt_so_thuc(
                _lay(raw, "gia_tri_toi_thieu", "lam_sach.era5"),
                "gia_tri_toi_thieu",
            ),
            gia_tri_toi_da=_kt_so_thuc(
                _lay(raw, "gia_tri_toi_da", "lam_sach.era5"), "gia_tri_toi_da"
            ),
            mui_gio_bu=_kt_so_nguyen(
                _lay(raw, "mui_gio_bu", "lam_sach.era5"), "mui_gio_bu"
            ),
        )


@dataclass(frozen=True)
class LamSachGeoNames:
    """Quy tac loc dia danh va chuan hoa ten tinh cho GeoNames."""

    ma_quoc_gia: str
    ma_tinh_chuan: str
    ma_tinh_khong_xac_dinh: str
    ma_phan_loai_can_dung: tuple[str, ...]
    hau_to_ma_lich_su: str
    buoc_luoi: float
    tien_to_ten_tinh: tuple[str, ...]
    hau_to_ten_tinh: tuple[str, ...]
    bang_tra_ten_tinh: dict[str, str]

    def __post_init__(self) -> None:
        if self.buoc_luoi <= 0:
            raise LoiCauHinh("'lam_sach.geonames.buoc_luoi' phai > 0.")

    @classmethod
    def tu_dict(cls, raw: object) -> "LamSachGeoNames":
        """Tao LamSachGeoNames tu dict.

        Tham so:
            raw: tu dien cau hinh lam_sach.geonames.

        Tra ve:
            Doi tuong LamSachGeoNames hop le.

        Ngoai le:
            LoiCauHinh: khi thieu cac ma hoac nguong khong hop le.
        """
        return cls(
            ma_quoc_gia=_kt_chuoi(
                _lay(raw, "ma_quoc_gia", "lam_sach.geonames"), "ma_quoc_gia"
            ),
            ma_tinh_chuan=_kt_chuoi(
                _lay(raw, "ma_tinh_chuan", "lam_sach.geonames"), "ma_tinh_chuan"
            ),
            ma_tinh_khong_xac_dinh=_kt_chuoi(
                _lay(raw, "ma_tinh_khong_xac_dinh", "lam_sach.geonames"),
                "ma_tinh_khong_xac_dinh",
            ),
            ma_phan_loai_can_dung=_kt_tuple_chuoi(
                _lay(raw, "ma_phan_loai_can_dung", "lam_sach.geonames"),
                "ma_phan_loai_can_dung",
            ),
            hau_to_ma_lich_su=_kt_chuoi(
                _lay(raw, "hau_to_ma_lich_su", "lam_sach.geonames"),
                "hau_to_ma_lich_su",
            ),
            buoc_luoi=_kt_so_thuc(
                _lay(raw, "buoc_luoi", "lam_sach.geonames"),
                "buoc_luoi",
            ),
            tien_to_ten_tinh=_kt_tuple_chuoi(
                _lay(raw, "tien_to_ten_tinh", "lam_sach.geonames"),
                "tien_to_ten_tinh",
            ),
            hau_to_ten_tinh=_kt_tuple_chuoi(
                _lay(raw, "hau_to_ten_tinh", "lam_sach.geonames"),
                "hau_to_ten_tinh",
            ),
            bang_tra_ten_tinh=_kt_dict_chuoi(
                _lay(raw, "bang_tra_ten_tinh", "lam_sach.geonames"),
                "bang_tra_ten_tinh",
            ),
        )


@dataclass(frozen=True)
class CauHinhLamSach:
    """Gom cau hinh lam sach theo tung nguon du lieu."""

    era5: LamSachERA5
    geonames: LamSachGeoNames

    @classmethod
    def tu_dict(cls, raw: object) -> "CauHinhLamSach":
        """Tao CauHinhLamSach tu dict.

        Tham so:
            raw: tu dien cau hinh muc lam_sach.

        Tra ve:
            Doi tuong CauHinhLamSach hop le.

        Ngoai le:
            LoiCauHinh: khi thieu muc era5 hoac geonames.
        """
        return cls(
            era5=LamSachERA5.tu_dict(_lay(raw, "era5", "lam_sach")),
            geonames=LamSachGeoNames.tu_dict(_lay(raw, "geonames", "lam_sach")),
        )


# Phan tich & bieu do


@dataclass(frozen=True)
class KhungGio:
    """Mot khung gio trong ngay gom nhan va khoang [gio_bat_dau, gio_ket_thuc]."""

    nhan: str
    gio_bat_dau: int
    gio_ket_thuc: int

    def __post_init__(self) -> None:
        if not (0 <= self.gio_bat_dau <= self.gio_ket_thuc <= 23):
            raise LoiCauHinh(
                f"Khung gio '{self.nhan}' phai thoa 0 <= gio_bat_dau <= gio_ket_thuc <= 23."
            )

    @classmethod
    def tu_dict(cls, raw: object) -> "KhungGio":
        """Tao KhungGio tu dict doc trong YAML.

        Tham so:
            raw: tu dien chua nhan, gio_bat_dau, gio_ket_thuc.

        Tra ve:
            Doi tuong KhungGio hop le.

        Ngoai le:
            LoiCauHinh: khi thieu khoa hoac khoang gio khong hop le.
        """
        return cls(
            nhan=_kt_chuoi(_lay(raw, "nhan", "phan_tich.khung_gio"), "nhan"),
            gio_bat_dau=_kt_so_nguyen(
                _lay(raw, "gio_bat_dau", "phan_tich.khung_gio"), "gio_bat_dau"
            ),
            gio_ket_thuc=_kt_so_nguyen(
                _lay(raw, "gio_ket_thuc", "phan_tich.khung_gio"), "gio_ket_thuc"
            ),
        )


@dataclass(frozen=True)
class CauHinhPhanTich:
    """Tham so thoi gian, nguong mua va khung gio cho khau phan tich."""

    ngay_bat_dau: str
    ngay_ket_thuc: str
    nguong_gio_mua_mm: float
    khung_gio_tan_tam: str
    khung_gio: tuple[KhungGio, ...]
    thu_tu_mien: tuple[str, ...]

    def __post_init__(self) -> None:
        if self.nguong_gio_mua_mm < 0:
            raise LoiCauHinh("'phan_tich.nguong_gio_mua_mm' phai >= 0.")
        nhan_hop_le = {kg.nhan for kg in self.khung_gio}
        if self.khung_gio_tan_tam not in nhan_hop_le:
            raise LoiCauHinh(
                f"'khung_gio_tan_tam' ({self.khung_gio_tan_tam!r}) "
                "phai nam trong danh sach khung_gio."
            )

    @classmethod
    def tu_dict(cls, raw: object) -> "CauHinhPhanTich":
        """Tao CauHinhPhanTich tu dict.

        Tham so:
            raw: tu dien cau hinh muc phan_tich.

        Tra ve:
            Doi tuong CauHinhPhanTich hop le.

        Ngoai le:
            LoiCauHinh: khi thieu khoa hoac gia tri tham so khong hop le.
        """
        ds_kg = _lay(raw, "khung_gio", "phan_tich")
        if not isinstance(ds_kg, list) or not ds_kg:
            raise LoiCauHinh("'phan_tich.khung_gio' phai la danh sach khong rong.")
        return cls(
            ngay_bat_dau=_kt_chuoi(
                _lay(raw, "ngay_bat_dau", "phan_tich"), "ngay_bat_dau"
            ),
            ngay_ket_thuc=_kt_chuoi(
                _lay(raw, "ngay_ket_thuc", "phan_tich"), "ngay_ket_thuc"
            ),
            nguong_gio_mua_mm=_kt_so_thuc(
                _lay(raw, "nguong_gio_mua_mm", "phan_tich"), "nguong_gio_mua_mm"
            ),
            khung_gio_tan_tam=_kt_chuoi(
                _lay(raw, "khung_gio_tan_tam", "phan_tich"), "khung_gio_tan_tam"
            ),
            khung_gio=tuple(KhungGio.tu_dict(kg) for kg in ds_kg),
            thu_tu_mien=_kt_tuple_chuoi(
                _lay(raw, "thu_tu_mien", "phan_tich"), "thu_tu_mien"
            ),
        )


@dataclass(frozen=True)
class CauHinhBieuDo:
    """Tham so do phan giai va bang mau cho khau ve bieu do."""

    dpi: int
    mau_mien: dict[str, str]
    mau_tan_tam: str

    def __post_init__(self) -> None:
        if self.dpi < 150:
            raise LoiCauHinh("'bieu_do.dpi' phai >= 150 theo yeu cau do an.")

    @classmethod
    def tu_dict(cls, raw: object) -> "CauHinhBieuDo":
        """Tao CauHinhBieuDo tu dict.

        Tham so:
            raw: tu dien cau hinh muc bieu_do.

        Tra ve:
            Doi tuong CauHinhBieuDo hop le.

        Ngoai le:
            LoiCauHinh: khi dpi < 150 hoac thieu bang mau.
        """
        return cls(
            dpi=_kt_so_nguyen(_lay(raw, "dpi", "bieu_do"), "dpi"),
            mau_mien=_kt_dict_chuoi(
                _lay(raw, "mau_mien", "bieu_do"), "bieu_do.mau_mien"
            ),
            mau_tan_tam=_kt_chuoi(
                _lay(raw, "mau_tan_tam", "bieu_do"), "mau_tan_tam"
            ),
        )


# Cau hinh tong hop


@dataclass(frozen=True)
class CauHinh:
    """Lop tong hop toan bo cau hinh du an tu tep cau_hinh.yaml."""

    du_an: DuAn
    duong_dan: DuongDan
    nap: CauHinhNap
    lam_sach: CauHinhLamSach
    phan_tich: CauHinhPhanTich
    bieu_do: CauHinhBieuDo

    @classmethod
    def tu_yaml(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Doc tep YAML, kiem tra hop le va tra ve doi tuong CauHinh.

        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh bat bien da qua kiem tra.

        Ngoai le:
            LoiCauHinh: khi tep khong ton tai, sai cu phap YAML hoac
                thieu/sai gia tri tham so bat buoc.
        """
        tep = Path(duong_dan)
        if not tep.exists() or not tep.is_file():
            raise LoiCauHinh(f"Khong tim thay tep cau hinh: {tep}")
        try:
            with tep.open(encoding="utf-8") as f:
                raw = yaml.safe_load(f)
        except yaml.YAMLError as exc:
            raise LoiCauHinh(f"Loi cu phap YAML trong {tep}: {exc}") from exc

        if not isinstance(raw, dict):
            raise LoiCauHinh("Noi dung tep cau_hinh.yaml phai la dict.")

        return cls(
            du_an=DuAn.tu_dict(_lay(raw, "du_an", "goc")),
            duong_dan=DuongDan.tu_dict(_lay(raw, "duong_dan", "goc")),
            nap=CauHinhNap.tu_dict(_lay(raw, "nap", "goc")),
            lam_sach=CauHinhLamSach.tu_dict(_lay(raw, "lam_sach", "goc")),
            phan_tich=CauHinhPhanTich.tu_dict(_lay(raw, "phan_tich", "goc")),
            bieu_do=CauHinhBieuDo.tu_dict(_lay(raw, "bieu_do", "goc")),
        )

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Tim va doc tep cau_hinh.yaml o thu muc hien tai hoac goc du an.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh mac dinh cua du an.

        Ngoai le:
            LoiCauHinh: khi khong tim thay hoac tep cau hinh khong hop le.
        """
        tep_hien_tai = Path("cau_hinh.yaml")
        if tep_hien_tai.is_file():
            return cls.tu_yaml(tep_hien_tai)
        tep_goc = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
        return cls.tu_yaml(tep_goc)