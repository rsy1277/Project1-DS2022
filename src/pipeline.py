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

def transform(red, white):
    """Clean, combine, and summarize the wine datasets."""

    # 1. Create copies of the original DataFrames
    red = red.copy()
    white = white.copy()

    # 2. Identify the wine type
    red["wine_type"] = "red"
    white["wine_type"] = "white"

    # 3. Combine the two datasets
    combined = pd.concat([red, white], ignore_index=True)

    # 4. Standardize column names
    combined.columns = (
        combined.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # 5. Convert relevant columns to numeric values
    combined["alcohol"] = pd.to_numeric(
        combined["alcohol"], errors="coerce"
    )

    combined["quality"] = pd.to_numeric(
        combined["quality"], errors="coerce"
    )

    # 6. Remove missing values in required columns
    combined = combined.dropna(
        subset=["alcohol", "quality"]
    )

    # 7. Remove invalid values
    combined = combined[
        (combined["alcohol"] > 0)
        & (combined["alcohol"] <= 100)
        & (combined["quality"].between(0, 10))
        & (combined["quality"] % 1 == 0)
    ]

    # 8. Group and summarize the data
    summary = (
        combined.groupby(["wine_type", "quality"])
        .agg(
            avg_alcohol=("alcohol", "mean"),
            wine_count=("alcohol", "count")
        )
        .reset_index()
    )

    # 9. Round average alcohol content
    summary["avg_alcohol"] = summary["avg_alcohol"].round(2)

    return summary

def load(summary, output_dir):
    """Save the transformed wine summary to a CSV file."""

    output_dir = Path(output_dir)

    # Create the output directory if it does not exist
    output_dir.mkdir(parents=True, exist_ok=True)

    # Define the output file path
    output_path = output_dir / "wine_summary.csv"

    # Save the DataFrame as a CSV file
    summary.to_csv(output_path, index=False)

    return output_path

if __name__ == "__main__":

    # Extract
    red, white = extract("data")

    # Transform
    summary = transform(red, white)

    # Load
    output_path = load(summary, "output")

    print(summary.to_string(index=False))
    print("\nSummary rows:", len(summary))
    print("Total wines:", summary["wine_count"].sum())
    print("Output saved to:", output_path)
    