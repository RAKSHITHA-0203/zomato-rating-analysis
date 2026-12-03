"""Dataset loading helpers."""

from pathlib import Path

import pandas as pd


DATASET_URL = "https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants"


def load_restaurant_data(csv_path: Path) -> pd.DataFrame:
    """Load a non-empty restaurant CSV or explain how to supply the dataset."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(
            "Restaurant dataset not found at "
            f"'{path}'. Download the Bengaluru dataset from {DATASET_URL}, "
            "review its terms, and place the CSV at data/zomato.csv (or pass "
            "its path with --input)."
        )

    data = pd.read_csv(path, low_memory=False)
    if data.empty:
        raise ValueError(f"The dataset at '{path}' contains no records.")
    return data
