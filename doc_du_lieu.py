import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
import pathlib

class DocDuLieu(ABC):
    def __init__(self, ten, file_path):
        self.ten = ten
        self.file_path = file_path
        self.df = None

    def tai_du_lieu(self):
        """Tai data tu file"""
        self.df = pd.read_csv(
            self.file_path,
            parse_dates=["time", "valid_time"]
        )
        return self.df

    def overview(self):
        print("Kích thước:", self.df.shape)
        print("\nKiểu dữ liệu:")
        print(self.df.dtypes)
        print("\nThông tin:")
        self.df.info()
    
    @abstractmethod
    def XuLyDuLieu(self):
        """Xu ly cac cot cho bo du lieu"""

    def export_data(self, file_name):
        self.df.to_csv(file_name, index=False)

class DocDuLieu1(DocDuLieu):
    """Bo xu ly cho du lieu 1"""
    def XuLyDuLieu(self):
        """Xu ly xoa N/A cho cac cot time va tp"""
        self.df = self.df.dropna(subset=["time", "tp"])


if __name__ == "__main__":
    path_du_lieu_1 = "C:\Hoc_tap\Python Learning\Do_an\era5_data.csv"
    du_lieu_1 = DocDuLieu1("Du Lieu 1",path_du_lieu_1)
    du_lieu_1.tai_du_lieu()
    print("------Truoc khi xu ly---------")
    du_lieu_1.overview()
    du_lieu_1.XuLyDuLieu()
    print("------Sau khi xu ly---------")
    du_lieu_1.overview()
    du_lieu_1.export_data("era5_data_clean.csv")