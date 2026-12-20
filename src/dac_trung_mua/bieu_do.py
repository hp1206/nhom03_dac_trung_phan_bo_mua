"""Ve va xuat bo 5 bieu do ket qua phan tich phan bo mua theo gio va ba mien."""

from pathlib import Path

import matplotlib

if "inline" not in matplotlib.get_backend().lower():
    matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinh, CauHinhBieuDo
from .lop_co_so import BoNapDuLieu, LoiDuLieu
from .phan_tich import BoPhanTich

_NHAN_MIEN: dict[str, str] = {
    "Bac": "Bắc Bộ",
    "Trung": "Trung Bộ",
    "Nam": "Nam Bộ",
}

_LECH_NHAN_TINH: dict[str, tuple[int, int]] = {
    "tuyen quang": (-70, -2),
    "lao cai": (6, 8),
    "dien bien": (6, -12),
    "thai nguyen": (6, 9),
    "son la": (-42, -12),
    "cao bang": (6, -10),
    "vinh long": (6, -12),
    "can tho": (6, 10),
    "an giang": (8, -2),
}


class BoVeBieuDo:
    """Dung va xuat bo 5 bieu do chinh thuc phuc vu cau hoi phan tich ra PNG."""

    def __init__(
        self,
        cau_hinh_bd: CauHinhBieuDo,
        bo_phan_tich: BoPhanTich,
    ) -> None:
        """Khoi tao bo ve bieu do voi cau hinh mau/dpi va bo phan tich.

        Tham so:
            cau_hinh_bd: doi tuong CauHinhBieuDo tu cau_hinh.yaml.
            bo_phan_tich: doi tuong BoPhanTich dung de tong hop so lieu ve.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            Khong co.
        """
        self._cau_hinh = cau_hinh_bd
        self._bo_phan_tich = bo_phan_tich

    def __repr__(self) -> str:
        """Tra ve chuoi bieu dien gon cua bo ve bieu do.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi bieu dien do phan giai dpi va bo phan tich di kem.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoVeBieuDo(dpi={self._cau_hinh.dpi!r}, "
            f"bo_phan_tich={self._bo_phan_tich!r})"
        )

    @property
    def cau_hinh(self) -> CauHinhBieuDo:
        """Tra ve doi tuong cau hinh bieu do hien tai.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinhBieuDo.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh

    def _nhan_mien(self, ma_mien: str) -> str:
        """Doi ma mien (Bac/Trung/Nam) sang ten hien thi tieng Viet."""
        return _NHAN_MIEN.get(ma_mien, ma_mien)

    def _nhan_giai_doan(self, du_lieu: pd.DataFrame) -> str:
        """Dinh dang khoang thoi gian mua vat ly tu du_lieu (vd: '1/2024-9/2026')."""
        tg_mua = pd.to_datetime(du_lieu["valid_time"]) - pd.Timedelta(hours=1)
        bd, kt = tg_mua.min(), tg_mua.max()
        if (bd.year, bd.month) == (kt.year, kt.month):
            return f"{bd.month}/{bd.year}"
        return f"{bd.month}/{bd.year}-{kt.month}/{kt.year}"

    def _luu_hinh(self, fig: plt.Figure, tep_ra: Path) -> Path:
        """Can bo cuc, xuat tep PNG theo dpi cau hinh va dong hinh de giai phong RAM."""
        fig.tight_layout()
        fig.savefig(tep_ra, dpi=self._cau_hinh.dpi)
        plt.close(fig)
        return tep_ra

    def _ve_h1_dien_bien_24h(
        self,
        theo_mien_gio: pd.DataFrame,
        tep_ra: Path,
        nhan_gd: str,
    ) -> Path:
        """Ve hinh 1: dien bien 24 gio ve tan suat (%) va cuong do mua (mm/gio)."""
        qt = self._bo_phan_tich.quy_tac
        kg_tt = next(
            (kg for kg in qt.khung_gio if kg.nhan == qt.khung_gio_tan_tam),
            None,
        )

        fig, axs = plt.subplots(1, 2, figsize=(13, 5))
        cau_hinh_o = [
            (
                axs[0],
                "tan_suat_mua_pct",
                "Tần suất xuất hiện mưa (%)",
                "A. Tần suất xuất hiện mưa theo giờ trong ngày",
            ),
            (
                axs[1],
                "cuong_do_tb_gio_mua_mm",
                "Cường độ mưa trung bình khi có mưa (mm/giờ)",
                "B. Cường độ mưa trung bình theo giờ trong ngày",
            ),
        ]

        for ax, cot_y, nhan_y, tieu_de in cau_hinh_o:
            if kg_tt is not None:
                ax.axvspan(
                    kg_tt.gio_bat_dau,
                    kg_tt.gio_ket_thuc,
                    color=self._cau_hinh.mau_tan_tam,
                    alpha=0.55,
                    label=f"Giờ tan tầm ({qt.khung_gio_tan_tam})",
                )
            for mien in qt.thu_tu_mien:
                nhom = theo_mien_gio.loc[theo_mien_gio["mien"].astype(str) == mien]
                if nhom.empty:
                    continue
                mau = self._cau_hinh.mau_mien.get(mien, "#333333")
                ax.plot(
                    nhom["gio"],
                    nhom[cot_y],
                    marker="o",
                    markersize=4,
                    linewidth=2,
                    color=mau,
                    label=self._nhan_mien(mien),
                )
                dinh = nhom.loc[nhom[cot_y].idxmax()]
                ax.scatter([dinh["gio"]], [dinh[cot_y]], color=mau, s=45, zorder=5)

            ax.set_title(tieu_de, fontsize=11, fontweight="bold")
            ax.set_xlabel("Giờ bắt đầu khoảng mưa 1 giờ (UTC+7)")
            ax.set_ylabel(nhan_y)
            ax.set_xticks(range(0, 24, 2))
            ax.set_xlim(-0.5, 23.5)
            ax.set_ylim(bottom=0)
            ax.grid(True, linestyle="--", alpha=0.35)
            ax.legend(frameon=True, fontsize=9)

        fig.suptitle(
            f"Phân hóa tần suất và cường độ mưa theo 24 giờ giữa ba miền ({nhan_gd})",
            fontsize=13,
            fontweight="bold",
        )
        return self._luu_hinh(fig, tep_ra)

    def _ve_h2_khung_gio_va_tan_tam(
        self,
        theo_mien_kg: pd.DataFrame,
        tep_ra: Path,
        nhan_gd: str,
    ) -> Path:
        """Ve hinh 2: bieu do cot nhom so sanh tan suat mua (%) theo 6 khung gio."""
        qt = self._bo_phan_tich.quy_tac
        ds_kg = [kg.nhan for kg in qt.khung_gio]
        ds_mien = [
            m for m in qt.thu_tu_mien if (theo_mien_kg["mien"].astype(str) == m).any()
        ]
        vi_tri = np.arange(len(ds_kg))
        do_rong = 0.25

        fig, ax = plt.subplots(figsize=(11, 5.2))

        if qt.khung_gio_tan_tam in ds_kg:
            idx_tt = ds_kg.index(qt.khung_gio_tan_tam)
            ax.axvspan(
                idx_tt - 0.45,
                idx_tt + 0.45,
                color=self._cau_hinh.mau_tan_tam,
                alpha=0.5,
                label=f"Khung giờ tan tầm ({qt.khung_gio_tan_tam})",
            )

        for i, mien in enumerate(ds_mien):
            nhom = theo_mien_kg.loc[theo_mien_kg["mien"].astype(str) == mien]
            gia_tri = [
                float(
                    nhom.loc[
                        nhom["khung_gio"].astype(str) == kg, "tan_suat_mua_pct"
                    ].iloc[0]
                )
                if not nhom.loc[nhom["khung_gio"].astype(str) == kg].empty
                else 0.0
                for kg in ds_kg
            ]
            lech = (i - (len(ds_mien) - 1) / 2) * do_rong
            mau = self._cau_hinh.mau_mien.get(mien, "#333333")
            cot_ve = ax.bar(
                vi_tri + lech,
                gia_tri,
                width=do_rong,
                color=mau,
                label=self._nhan_mien(mien),
            )
            for thanh, gt in zip(cot_ve, gia_tri):
                ax.text(
                    thanh.get_x() + thanh.get_width() / 2,
                    gt + 0.4,
                    f"{gt:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=7.5,
                )

        ax.set_title(
            f"So sánh tần suất xuất hiện mưa theo khung giờ giữa ba miền ({nhan_gd})",
            fontsize=12,
            fontweight="bold",
        )
        ax.set_xlabel("Khung giờ trong ngày (UTC+7)")
        ax.set_ylabel("Tần suất xuất hiện mưa (%)")
        ax.set_xticks(vi_tri)
        ax.set_xticklabels(ds_kg)
        ax.set_ylim(
            bottom=0,
            top=max(float(theo_mien_kg["tan_suat_mua_pct"].max()) * 1.15, 5.0),
        )
        ax.grid(True, axis="y", linestyle="--", alpha=0.35)
        ax.legend(frameon=True, fontsize=9)
        return self._luu_hinh(fig, tep_ra)

    def _ve_h3_boxplot_cuong_do(
        self,
        du_lieu: pd.DataFrame,
        tep_ra: Path,
    ) -> Path:
        """Ve hinh 3: bieu do hop cuong do mua theo 6 khung gio va gio tan tam."""
        qt = self._bo_phan_tich.quy_tac
        df_mua = du_lieu.loc[du_lieu["co_mua"]]
        ds_kg = [kg.nhan for kg in qt.khung_gio]
        du_lieu_kg = [
            df_mua.loc[df_mua["khung_gio"].astype(str) == kg, "tp"].to_numpy()
            for kg in ds_kg
        ]

        tan_tam = qt.khung_gio_tan_tam
        df_tt_mua = df_mua.loc[df_mua["khung_gio"].astype(str) == tan_tam]
        nhom_tt: list[tuple[str, np.ndarray, str]] = []
        for mien in qt.thu_tu_mien:
            vals = df_tt_mua.loc[df_tt_mua["mien"].astype(str) == mien, "tp"].to_numpy()
            if len(vals) > 0:
                nhom_tt.append(
                    (
                        self._nhan_mien(mien),
                        vals,
                        self._cau_hinh.mau_mien.get(mien, "#555555"),
                    )
                )
        co_hcm = False
        if "ten_chuan" in df_tt_mua.columns:
            hcm_vals = df_tt_mua.loc[
                df_tt_mua["ten_chuan"] == "ho chi minh", "tp"
            ].to_numpy()
            if len(hcm_vals) > 0:
                nhom_tt.append(("★ TP. Hồ Chí Minh", hcm_vals, "#d62728"))
                co_hcm = True

        fig, axs = plt.subplots(1, 2, figsize=(14, 5.4))
        kieu_mean = {
            "marker": "D",
            "markerfacecolor": "crimson",
            "markeredgecolor": "crimson",
            "markersize": 5,
        }
        kieu_med = {"color": "#111111", "linewidth": 1.6}

        bp1 = axs[0].boxplot(
            du_lieu_kg,
            orientation="horizontal",
            tick_labels=ds_kg,
            showfliers=False,
            showmeans=True,
            patch_artist=True,
            meanprops=kieu_mean,
            medianprops=kieu_med,
        )
        for patch, kg in zip(bp1["boxes"], ds_kg):
            patch.set_facecolor("#ffd166" if kg == tan_tam else "#a8dadc")
        axs[0].set_title(
            "A. Phân bố cường độ mưa theo 6 khung giờ (toàn quốc)",
            fontsize=10.8,
            fontweight="bold",
        )
        axs[0].set_xlabel("Cường độ lượng mưa khi có mưa (mm/giờ)")
        axs[0].set_ylabel("Khung giờ (UTC+7)")
        axs[0].set_xlim(left=0)
        axs[0].grid(True, axis="x", linestyle="--", alpha=0.35)

        if nhom_tt:
            bp2 = axs[1].boxplot(
                [vals for _, vals, _ in nhom_tt],
                orientation="horizontal",
                tick_labels=[nhan for nhan, _, _ in nhom_tt],
                showfliers=False,
                showmeans=True,
                patch_artist=True,
                meanprops=kieu_mean,
                medianprops=kieu_med,
            )
            for patch, (_, _, mau) in zip(bp2["boxes"], nhom_tt):
                patch.set_facecolor(mau)
                patch.set_alpha(0.6)
        pham_vi_b = "3 miền & TP.HCM" if co_hcm else "3 miền"
        axs[1].set_title(
            f"B. Cường độ mưa giờ tan tầm ({tan_tam}): {pham_vi_b}",
            fontsize=10.8,
            fontweight="bold",
        )
        axs[1].set_xlabel("Cường độ lượng mưa khi có mưa (mm/giờ)")
        axs[1].set_xlim(left=0)
        axs[1].grid(True, axis="x", linestyle="--", alpha=0.35)

        fig.suptitle(
            "Phân bố cường độ mưa khi có mưa"
            " (ẩn ngoại lai; thoi đỏ = trung bình, vạch đen = trung vị)",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, tep_ra)

    def _ve_h4_ban_do_toa_do_tan_tam(
        self,
        theo_toa_do_tt: pd.DataFrame,
        tep_ra: Path,
        nhan_gd: str,
    ) -> Path:
        """Ve hinh 4: ban do toa do xac suat (%) va cuong do (mm/gio) gio tan tam."""
        tan_tam = self._bo_phan_tich.quy_tac.khung_gio_tan_tam
        fig, axs = plt.subplots(1, 2, figsize=(11.5, 6.2))
        cau_hinh_o = [
            (
                axs[0],
                "tan_suat_mua_pct",
                "YlGnBu",
                "Tần suất xuất hiện mưa (%)",
                f"A. Xác suất mưa giờ tan tầm ({tan_tam})",
            ),
            (
                axs[1],
                "cuong_do_tb_gio_mua_mm",
                "YlOrRd",
                "Cường độ mưa TB khi có mưa (mm/giờ)",
                f"B. Lượng mưa TB giờ tan tầm ({tan_tam})",
            ),
        ]

        lon_min = float(theo_toa_do_tt["longitude"].min()) - 0.35
        lon_max = float(theo_toa_do_tt["longitude"].max()) + 0.35
        lat_min = float(theo_toa_do_tt["latitude"].min()) - 0.35
        lat_max = float(theo_toa_do_tt["latitude"].max()) + 0.35

        for ax, cot_mau, cmap, nhan_cbar, tieu_de in cau_hinh_o:
            sc = ax.scatter(
                theo_toa_do_tt["longitude"],
                theo_toa_do_tt["latitude"],
                c=theo_toa_do_tt[cot_mau],
                cmap=cmap,
                s=22,
                marker="s",
                edgecolors="none",
            )
            ax.set_aspect("equal")
            ax.set_xlim(lon_min, lon_max)
            ax.set_ylim(lat_min, lat_max)
            ax.set_title(tieu_de, fontsize=11, fontweight="bold")
            ax.set_xlabel("Kinh độ (°E)")
            ax.set_ylabel("Vĩ độ (°N)")
            ax.grid(True, linestyle="--", alpha=0.35)
            fig.colorbar(sc, ax=ax, shrink=0.85, label=nhan_cbar)

        fig.suptitle(
            f"Phân bố xác suất và cường độ mưa giờ tan tầm ({tan_tam})"
            f" trên lưới 0.25° ({nhan_gd})",
            fontsize=12,
            fontweight="bold",
        )
        return self._luu_hinh(fig, tep_ra)

    def _ve_h5_scatter_bac_vs_nam(
        self,
        theo_tinh_tt: pd.DataFrame,
        tep_ra: Path,
    ) -> Path:
        """Ve hinh 5: scatter tuong quan nguoc chieu Bac Bo vs Nam Bo gio tan tam."""
        tan_tam = self._bo_phan_tich.quy_tac.khung_gio_tan_tam
        cau_hinh_o = [
            (
                "Bac",
                "A. Bắc Bộ: mưa nhiều giờ hơn nhưng cường độ nhẹ hơn",
                {
                    "Đồng bằng sông Hồng": ("#1f77b4", "o"),
                    "Trung du và miền núi phía Bắc": ("#17becf", "^"),
                },
            ),
            (
                "Nam",
                "B. Nam Bộ: mưa nhiều giờ hơn đi kèm cường độ mạnh hơn",
                {
                    "Đông Nam Bộ": ("#d62728", "s"),
                    "Đồng bằng sông Cửu Long": ("#2ca02c", "o"),
                },
            ),
        ]

        fig, axs = plt.subplots(1, 2, figsize=(14, 5.8), sharey=True)

        for ax, (ma_mien, tieu_de, kieu_vung) in zip(axs, cau_hinh_o):
            nhom_mien = theo_tinh_tt.loc[
                theo_tinh_tt["mien"].astype(str) == ma_mien
            ].copy()
            if len(nhom_mien) < 2:
                continue
            x = nhom_mien["tan_suat_mua_pct"]
            y = nhom_mien["cuong_do_tb_gio_mua_mm"]
            if x.nunique() >= 2 and y.nunique() >= 2:
                r_p = float(x.corr(y))
                r_s = float(x.rank().corr(y.rank()))
                he_so = np.polyfit(x, y, 1)
                x_line = np.linspace(float(x.min()) - 0.8, float(x.max()) + 0.8, 100)
                ax.plot(
                    x_line,
                    he_so[0] * x_line + he_so[1],
                    color="#444444",
                    linestyle="--",
                    linewidth=1.6,
                    alpha=0.8,
                    label=f"Xu hướng tuyến tính (r={r_p:+.2f}, ρ={r_s:+.2f})",
                )

            for vung, (mau, marker) in kieu_vung.items():
                sub = nhom_mien.loc[nhom_mien["vung_kt_xh"] == vung]
                if sub.empty:
                    continue
                ax.scatter(
                    sub["tan_suat_mua_pct"],
                    sub["cuong_do_tb_gio_mua_mm"],
                    color=mau,
                    marker=marker,
                    s=75,
                    alpha=0.9,
                    edgecolors="white",
                    linewidth=0.6,
                    label=vung,
                    zorder=4,
                )

            nhom_sap = nhom_mien.sort_values("tan_suat_mua_pct").reset_index(drop=True)
            for i, row in nhom_sap.iterrows():
                ma_tinh = str(row["ten_chuan"])
                ten = "★ TP.HCM" if ma_tinh == "ho chi minh" else str(row["ten_tinh"])
                la_noi_bat = ma_tinh in {"ho chi minh", "ha noi", "lai chau"}
                dx, dy = _LECH_NHAN_TINH.get(ma_tinh, (5, 6 if i % 2 == 0 else -11))
                ax.annotate(
                    ten,
                    xy=(row["tan_suat_mua_pct"], row["cuong_do_tb_gio_mua_mm"]),
                    xytext=(dx, dy),
                    textcoords="offset points",
                    fontsize=8,
                    fontweight="bold" if la_noi_bat else "normal",
                    color="#b30000" if ma_tinh == "ho chi minh" else "#222222",
                )

            ax.set_title(tieu_de, fontsize=11, fontweight="bold")
            ax.set_xlabel(f"Tần suất xuất hiện mưa giờ tan tầm {tan_tam} (%)")
            ax.set_xlim(float(x.min()) - 2.0, float(x.max()) + 3.2)
            ax.grid(True, linestyle="--", alpha=0.35)
            ax.legend(fontsize=8.5, frameon=True, loc="best")

        axs[0].set_ylabel("Cường độ mưa TB khi có mưa (mm/giờ)")
        fig.suptitle(
            f"Tương quan ngược chiều giữa Bắc Bộ và Nam Bộ"
            f" trong khung giờ tan tầm ({tan_tam})",
            fontsize=13,
            fontweight="bold",
        )
        return self._luu_hinh(fig, tep_ra)

    def ve_tat_ca(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve day du 5 bieu do ket qua chinh thuc va luu vao thu_muc_ra.

        Tham so:
            df: bang du lieu da lam sach va hop nhat co cot mien, valid_time, tp.
            thu_muc_ra: thu muc dich de luu cac tep .png.

        Tra ve:
            Danh sach duong dan cac tep .png da xuat.

        Ngoai le:
            LoiDuLieu: khi df rong.
            LoiThieuCot: khi df thieu cot can thiet de ve.
        """
        if df.empty:
            raise LoiDuLieu("Bang du lieu ve bieu do rong.")
        BoNapDuLieu.kiem_tra_cot(df, ("valid_time", "tp", "mien"))

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)

        du_lieu = self._bo_phan_tich.gan_cot_dan_xuat(df)
        nhan_gd = self._nhan_giai_doan(du_lieu)
        theo_mien_gio = self._bo_phan_tich._tong_hop_da_gan_cot(
            du_lieu, ["mien", "gio"]
        )
        theo_mien_kg = self._bo_phan_tich._tong_hop_da_gan_cot(
            du_lieu, ["mien", "khung_gio"]
        )

        ds_hinh = [
            self._ve_h1_dien_bien_24h(
                theo_mien_gio,
                thu_muc / "h1_dien_bien_24h_theo_mien.png",
                nhan_gd,
            ),
            self._ve_h2_khung_gio_va_tan_tam(
                theo_mien_kg,
                thu_muc / "h2_tan_suat_theo_khung_gio.png",
                nhan_gd,
            ),
            self._ve_h3_boxplot_cuong_do(
                du_lieu, thu_muc / "h3_boxplot_cuong_do_mua.png"
            ),
        ]

        tan_tam = self._bo_phan_tich.quy_tac.khung_gio_tan_tam
        df_tt = du_lieu.loc[du_lieu["khung_gio"].astype(str) == tan_tam]

        if not df_tt.empty and {"latitude", "longitude"}.issubset(df_tt.columns):
            theo_toa_do_tt = self._bo_phan_tich._tong_hop_da_gan_cot(
                df_tt, ["latitude", "longitude"]
            )
            ds_hinh.append(
                self._ve_h4_ban_do_toa_do_tan_tam(
                    theo_toa_do_tt,
                    thu_muc / "h4_ban_do_toa_do_tan_tam.png",
                    nhan_gd,
                )
            )

        cot_scatter = {"ten_chuan", "ten_tinh", "vung_kt_xh", "mien"}
        if not df_tt.empty and cot_scatter.issubset(df_tt.columns):
            theo_tinh_tt = self._bo_phan_tich._tong_hop_da_gan_cot(
                df_tt, ["ten_chuan", "ten_tinh", "vung_kt_xh", "mien"]
            )
            if (
                (theo_tinh_tt["mien"].astype(str) == "Bac").sum() >= 2
                and (theo_tinh_tt["mien"].astype(str) == "Nam").sum() >= 2
            ):
                ds_hinh.append(
                    self._ve_h5_scatter_bac_vs_nam(
                        theo_tinh_tt,
                        thu_muc / "h5_scatter_bac_vs_nam_tan_tam.png",
                    )
                )

        return ds_hinh


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va xuat bo bieu do ket qua ra thu muc chi dinh.

    Tham so:
        df: bang du lieu da lam sach va hop nhat.
        thu_muc_ra: thu muc luu cac tep hinh .png.

    Tra ve:
        Danh sach duong dan cac tep bieu do da xuat.

    Ngoai le:
        LoiCauHinh: khi khong doc duoc cau_hinh.yaml.
        LoiDuLieu: khi df rong.
        LoiThieuCot: khi df thieu cot can thiet de ve.
    """
    cfg = CauHinh.mac_dinh()
    bo_pt = BoPhanTich(cfg.phan_tich)
    return BoVeBieuDo(cfg.bieu_do, bo_pt).ve_tat_ca(df, thu_muc_ra)
