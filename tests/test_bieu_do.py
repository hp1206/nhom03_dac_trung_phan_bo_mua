"""Kiem thu cho mo-dun bieu do (ve_bieu_do) va diem vao dong lenh chay.py."""

from pathlib import Path
import sys

import pandas as pd
import pytest

GOC_DU_AN = Path(__file__).resolve().parents[1]
for duong_dan in (GOC_DU_AN / "src", GOC_DU_AN):
    if str(duong_dan) not in sys.path:
        sys.path.insert(0, str(duong_dan))

import chay
from dac_trung_mua import ve_bieu_do
from dac_trung_mua.lop_co_so import LoiDuLieu, LoiThieuCot

@pytest.fixture
def bang_bieu_do_mau() -> pd.DataFrame:
    """Tao bang du lieu nho co du 3 mien, 6 tinh va nhieu khung gio de ve du 5 hinh."""
    tinh_info = [
        ("Hà Nội", "ha noi", "Đồng bằng sông Hồng", "Bac", 21.0, 105.75),
        ("Lai Châu", "lai chau", "Trung du và miền núi phía Bắc", "Bac", 22.5, 103.25),
        ("Huế", "hue", "Bắc Trung Bộ", "Trung", 16.5, 107.5),
        ("Đà Nẵng", "da nang", "Duyên hải Nam Trung Bộ và Tây Nguyên", "Trung", 15.75, 108.25),
        ("Thành phố Hồ Chí Minh", "ho chi minh", "Đông Nam Bộ", "Nam", 10.75, 106.75),
        ("Cần Thơ", "can tho", "Đồng bằng sông Cửu Long", "Nam", 10.0, 105.75),
    ]
    cac_gio = [2, 6, 10, 14, 17, 18, 21]
    dong = []
    for idx, (ten, chuan, vung, mien, lat, lon) in enumerate(tinh_info):
        for g in cac_gio:
            if g == 18 and idx % 2 == 1:
                tp = 0.0
            else:
                tp = round(0.2 * (idx + 1) + (1.2 if g in (14, 17, 18) else 0.0), 2)
            dong.append(
                {
                    "valid_time": pd.Timestamp(f"2024-07-15 {g:02d}:00:00"),
                    "latitude": lat,
                    "longitude": lon,
                    "tp": tp,
                    "ten_tinh": ten,
                    "ten_chuan": chuan,
                    "vung_kt_xh": vung,
                    "mien": mien,
                }
            )
    return pd.DataFrame(dong)


def test_ve_bieu_do_hop_le(bang_bieu_do_mau: pd.DataFrame, tmp_path: Path) -> None:
    """ve_bieu_do xuat du 5 tep PNG hop le va chi ghi ben trong thu_muc_ra."""
    thu_muc_ra = tmp_path / "hinh_ra"
    ds_hinh = ve_bieu_do(bang_bieu_do_mau, thu_muc_ra)

    assert len(ds_hinh) == 5
    for p in ds_hinh:
        assert p.is_file()
        assert p.suffix == ".png"
        assert p.stat().st_size > 0
        assert p.parent.resolve() == thu_muc_ra.resolve()


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: ve_bieu_do voi bang rong phai phat LoiDuLieu."""
    df_rong = pd.DataFrame(
        columns=["valid_time", "latitude", "longitude", "tp", "mien"]
    )
    with pytest.raises(LoiDuLieu):
        ve_bieu_do(df_rong, tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(
    bang_bieu_do_mau: pd.DataFrame, tmp_path: Path
) -> None:
    """Ca bien: thieu cot 'mien' phai phat LoiThieuCot."""
    with pytest.raises(LoiThieuCot):
        ve_bieu_do(bang_bieu_do_mau.drop(columns=["mien"]), tmp_path)


def test_chay_cli_giai_doan_khong_hop_le() -> None:
    """Ca bien CLI: truyen gia tri --giai-doan khong hop le phai thoat ma khac 0."""
    with pytest.raises(SystemExit) as exc:
        chay.main(["--giai-doan", "khong-hop-le"])
    assert exc.value.code != 0


def test_chay_cli_thieu_cau_hinh(capsys: pytest.CaptureFixture[str]) -> None:
    """Ca bien CLI: thieu tep cau hinh tra ve ma 1, in loi ro rang, khong truy vet."""
    ma = chay.main(["--giai-doan", "nap", "--cau-hinh", "khong_ton_tai.yaml"])
    err = capsys.readouterr().err

    assert ma != 0
    assert "Traceback" not in err
    assert "khong_ton_tai.yaml" in err


def test_ve_bieu_do_mien_khong_hop_le(
    bang_bieu_do_mau: pd.DataFrame, tmp_path: Path
) -> None:
    """Ca bien: cot mien toan gia tri ngoai cau hinh phai phat LoiDuLieu."""
    df_loi = bang_bieu_do_mau.copy()
    df_loi["mien"] = None
    with pytest.raises(LoiDuLieu):
        ve_bieu_do(df_loi, tmp_path)


def test_ve_bieu_do_mot_mien_khong_mua(
    bang_bieu_do_mau: pd.DataFrame, tmp_path: Path
) -> None:
    """Ca bien: 1 mien co 0 gio mua van ve duoc bieu do ma khong loi NaN."""
    df_kho = bang_bieu_do_mau.copy()
    df_kho.loc[df_kho["mien"] == "Trung", "tp"] = 0.0
    ds_hinh = ve_bieu_do(df_kho, tmp_path / "hinh_kho")

    assert len(ds_hinh) >= 3
    for p in ds_hinh:
        assert p.is_file()
        assert p.stat().st_size > 0

