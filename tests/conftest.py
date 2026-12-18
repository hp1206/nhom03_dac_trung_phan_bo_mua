"""Cau hinh dung chung cho bo kiem thu pytest."""

from pathlib import Path
import sys

import matplotlib

matplotlib.use("Agg")

GOC_DU_AN = Path(__file__).resolve().parents[1]
THU_MUC_SRC = GOC_DU_AN / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))
if str(GOC_DU_AN) not in sys.path:
    sys.path.insert(0, str(GOC_DU_AN))
