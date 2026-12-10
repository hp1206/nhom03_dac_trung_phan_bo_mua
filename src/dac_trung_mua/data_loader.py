import pandas as pd
import csv
from abc import ABC, abstractmethod
from pathlib import Path

class DataLoader(ABC):
    @abstractmethod
    def load_data(self):
        pass


class GeoNamesLoader(DataLoader):
    COLS = [
        "geonameid", "name", "asciiname", "alternatenames",
        "latitude", "longitude", "feature_class", "feature_code",
        "country_code", "cc2", "admin1_code", "admin2_code",
        "admin3_code", "admin4_code", "population", "elevation",
        "dem", "timezone", "modification_date"
    ]

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def load_data(self):
        return pd.read_csv(
            self.file_path,
            sep="\t",
            header=None,
            names=self.COLS,
            dtype=str,
            keep_default_na=False,
            quoting=csv.QUOTE_NONE,
            encoding="utf-8"
        )
