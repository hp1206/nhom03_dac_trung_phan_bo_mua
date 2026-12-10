
import pandas as pd
import geopandas as gpd

from .config import REGION_FILE
from .mappings import OLD_TO_NEW_CODE, CODE_TO_REGION


class GeoNamesProcessor:

    def __init__(self, dataframe):
        self.dataframe = dataframe.copy()

    def remove_historical_admin(self):
        self.dataframe = self.dataframe[
            self.dataframe["feature_code"] != "ADM1H"
        ].copy()
        return self

    def update_admin_code(self):
        self.dataframe["admin1_code"] = (
            self.dataframe["admin1_code"].replace(OLD_TO_NEW_CODE)
        )
        return self

    def add_region(self):
        region_by_code = (
            self.dataframe["admin1_code"].map(CODE_TO_REGION)
        )

        self.dataframe["region"] = region_by_code

        # Những bản ghi chưa xác định vùng theo mã tỉnh
        need = region_by_code.isna()

        # Chuyển tọa độ sang kiểu số
        lat = pd.to_numeric(
            self.dataframe["latitude"], errors="coerce"
        )
        lon = pd.to_numeric(
            self.dataframe["longitude"], errors="coerce"
        )

        # Kiểm tra tọa độ hợp lệ
        valid = (
            need
            & lat.between(-90, 90)
            & lon.between(-180, 180)
        )

        # Tạo GeoDataFrame chứa các điểm địa danh
        points = gpd.GeoDataFrame(
            {"row_id": self.dataframe.index[valid]},
            geometry=gpd.points_from_xy(
                lon[valid], lat[valid]
            ),
            crs="OGC:CRS84"
        )

        # Đọc Polygon 3 vùng
        regions = gpd.read_file(REGION_FILE)
        points = points.to_crs(regions.crs)

        # Xác định điểm thuộc Polygon nào
        joined = gpd.sjoin(
            points,
            regions[["region", "geometry"]],
            how="left",
            predicate="covered_by"
        )

        # Lấy vùng tương ứng với từng dòng dữ liệu
        matched = (
            joined.dropna(subset=["region"])
            .drop_duplicates("row_id")
            .set_index("row_id")["region"]
        )

        self.dataframe.loc[matched.index, "region"] = matched

        # Gán nhãn cho những bản ghi chưa được phân vùng
        self.dataframe["region"] = (
            self.dataframe["region"].fillna("Ngoài vùng")
        )

        self.dataframe.loc[
            ~valid & need, "region"
        ] = "Không xác định"

        return self

    def get_data(self):
        return self.dataframe
