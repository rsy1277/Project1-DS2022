import pandas as pd
from pandas.testing import assert_frame_equal

from src.pipeline import extract, transform, load, main

def test_extract(tmp_path):
    """Verify that both CSV files are extracted correctly."""

    red_sample = pd.DataFrame({
        "alcohol": [9.0, 11.0],
        "quality": [5, 6]
    })

    white_sample = pd.DataFrame({
        "alcohol": [10.0, 12.0],
        "quality": [5, 7]
    })

    red_sample.to_csv(
        tmp_path / "winequality-red.csv",
        sep=";",
        index=False
    )

    white_sample.to_csv(
        tmp_path / "winequality-white.csv",
        sep=";",
        index=False
    )

    red, white = extract(tmp_path)

    assert len(red) == 2
    assert len(white) == 2

    assert_frame_equal(red, red_sample)
    assert_frame_equal(white, white_sample)

def test_transform():
    """Verify that grouping and aggregation are correct."""

    red = pd.DataFrame({
        "alcohol": [9.0, 11.0, 12.0],
        "quality": [5, 5, 6]
    })

    white = pd.DataFrame({
        "alcohol": [10.0, 12.0],
        "quality": [5, 5]
    })

    result = transform(red, white)

    expected = pd.DataFrame({
        "wine_type": ["red", "red", "white"],
        "quality": [5, 6, 5],
        "avg_alcohol": [10.0, 12.0, 11.0],
        "wine_count": [2, 1, 2]
    })

    assert_frame_equal(result, expected)

def test_invalid_data():
    """Verify that missing and invalid records are rejected."""

    red = pd.DataFrame({
        "alcohol": [10.0, None, -5.0, "unknown", 12.0],
        "quality": [5, 5, 5, 5, 15]
    })

    white = pd.DataFrame({
        "alcohol": [11.0, 12.0, 13.0, 101.0],
        "quality": [6, None, 5.5, 6]
    })

    result = transform(red, white)

    expected = pd.DataFrame({
        "wine_type": ["red", "white"],
        "quality": [5, 6],
        "avg_alcohol": [10.0, 11.0],
        "wine_count": [1, 1]
    })

    assert_frame_equal(result, expected, check_dtype=False)

    assert result["wine_count"].sum() == 2

def test_load(tmp_path):
    """Verify that the summary is saved correctly."""

    summary = pd.DataFrame({
        "wine_type": ["red", "white"],
        "quality": [5, 6],
        "avg_alcohol": [10.0, 11.0],
        "wine_count": [2, 3]
    })

    output_path = load(summary, tmp_path)

    assert output_path.exists()

    assert output_path.name == "output_wine_summary.csv"

    saved_data = pd.read_csv(output_path)

    assert_frame_equal(saved_data, summary)

def test_pipeline(tmp_path):
    """Verify the complete extraction-to-loading process."""

    data_dir = tmp_path / "data"
    output_dir = tmp_path / "output"

    data_dir.mkdir()

    red = pd.DataFrame({
        "alcohol": [9.0, 11.0, -5.0],
        "quality": [5, 5, 5]
    })

    white = pd.DataFrame({
        "alcohol": [10.0, 12.0],
        "quality": [6, 6]
    })

    red.to_csv(
        data_dir / "winequality-red.csv",
        sep=";",
        index=False
    )

    white.to_csv(
        data_dir / "winequality-white.csv",
        sep=";",
        index=False
    )

    output_path = main(data_dir, output_dir)

    assert output_path.exists()

    result = pd.read_csv(output_path)

    expected = pd.DataFrame({
        "wine_type": ["red", "white"],
        "quality": [5, 6],
        "avg_alcohol": [10.0, 11.0],
        "wine_count": [2, 2]
    })

    assert_frame_equal(result, expected)