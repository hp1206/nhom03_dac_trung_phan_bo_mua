import yaml
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
CAU_HINH = GOC / "cau_hinh.yaml"

with open(CAU_HINH, "r", encoding="utf-8") as f:
    DOC = yaml.safe_load(f)