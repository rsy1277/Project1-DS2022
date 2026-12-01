import pandas as pd
from pathlib import Path


def extract(data_dir):
    """Read the red and white wine CSV files."""

    data_dir = Path(data_dir)

    red = pd.read_csv(
        data_dir / "winequality-red.csv", sep=";"
    )

    white = pd.read_csv(
        data_dir / "winequality-white.csv", sep=";"
    )

    return red, white

if __name__ == "__main__":
    red, white = extract("data")

    print("Red wine records:", len(red))
    print("White wine records:", len(white))
    print("Total records:", len(red) + len(white))