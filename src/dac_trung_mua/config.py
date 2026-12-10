from pathlib import Path

# Thư mục gốc của project
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Thư mục chứa dữ liệu GeoNames
GOC = PROJECT_ROOT / "VN"

# Đường dẫn các file Polygon
POLYGON_FILE = GOC / "vnm_admin1.geojson"
REGION_FILE = GOC / "vietnam_regions.geojson"