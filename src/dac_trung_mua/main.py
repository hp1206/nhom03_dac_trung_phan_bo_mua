    
from .config import GOC
from .data_loader import GeoNamesLoader
from .data_process import GeoNamesProcessor

def main():
    # Đọc dữ liệu GeoNames
    geonames = GeoNamesLoader(GOC / "VN.txt")
    df = geonames.load_data()

    # Chuyển sang CSV
    df.to_csv(
        GOC / "VN.csv",
        index=False,
        encoding="utf-8-sig"
    )
    print(f"Xong: {len(df)} dòng")

    # Đếm số dòng trống tại từng cột
    thieu = df.apply(lambda col: col.str.strip().eq("").sum())
    print("Số ô trống tại từng cột:")
    print(thieu)

    # Xử lý bộ dữ liệu GeoNames
    processor = GeoNamesProcessor(df)

    df_new = (
        processor
        .remove_historical_admin()
        .update_admin_code()
        .add_region()
        .get_data()
    )

    # Thống kê tỉnh/thành hiện tại
    tinh_hien_tai = df_new[
        (df_new["feature_class"] == "A")
        & (df_new["feature_code"] == "ADM1")
    ]

    print("Số tỉnh/thành bản hiện tại:", len(tinh_hien_tai))
    print(
        tinh_hien_tai[
            ["geonameid", "name", "feature_code", "admin1_code"]
        ].to_string(index=False)
    )

    # Lưu bộ dữ liệu mới, không sửa dữ liệu gốc
    df_new.to_csv(
        GOC / "VN_clean.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("Số dòng bộ dữ liệu sau lọc:", len(df_new))

    # Kiểm tra mã tỉnh bất thường
    ma_bat_thuong = df_new[
        df_new["admin1_code"].isin(["0Z", "00", ""])
    ]

    print("Các mã tỉnh bất thường:")
    print(
        ma_bat_thuong[
            [
                "geonameid",
                "name",
                "feature_class",
                "feature_code",
                "latitude",
                "longitude",
                "admin1_code",
                "region"
            ]
        ].to_string(index=False)
    )

if __name__ == "__main__":
    main()
