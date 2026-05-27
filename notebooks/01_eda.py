"""Initial exploratory checks for the COVID-19 dataset."""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = PROJECT_ROOT / "data" / "owid-covid-data.csv"

SUMMARY_COLUMNS = [
    "new_cases",
    "new_deaths",
    "total_cases",
    "total_deaths",
    "people_vaccinated",
]


def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Raw data file not found: {DATA_PATH}")

    return pd.read_csv(DATA_PATH, parse_dates=["date"])


def print_dataset_overview(df: pd.DataFrame) -> None:
    print("Dataset overview")
    print("-" * 16)
    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]:,}")
    print(f"Date range: {df['date'].min().date()} to {df['date'].max().date()}")
    print(f"Countries: {df['location'].nunique():,}")


def print_schema(df: pd.DataFrame) -> None:
    print("\nColumn types")
    print("-" * 12)
    for column, dtype in df.dtypes.items():
        print(f"{column:<30} {dtype}")


def print_missing_values(df: pd.DataFrame) -> None:
    missing = df.isna().sum()
    missing = missing[missing > 0].sort_values(ascending=False)

    print("\nMissing values")
    print("-" * 14)
    if missing.empty:
        print("No missing values found.")
        return

    missing_pct = (missing / len(df) * 100).round(1)
    for column, value in missing.items():
        print(f"{column:<30} {value:>8,} ({missing_pct[column]}%)")


def print_numeric_summary(df: pd.DataFrame) -> None:
    available_columns = [column for column in SUMMARY_COLUMNS if column in df.columns]

    print("\nNumeric summary")
    print("-" * 15)
    print(df[available_columns].describe().round(0).to_string())


def print_countries(df: pd.DataFrame) -> None:
    countries = (
        df[["location", "continent"]]
        .drop_duplicates()
        .sort_values("location")
        .reset_index(drop=True)
    )

    print("\nCountries included")
    print("-" * 18)
    for row in countries.itertuples(index=False):
        print(f"{row.location:<25} {row.continent}")


def main() -> None:
    print("COVID-19 data analysis: exploratory data analysis")
    print("=" * 50)

    df = load_data()
    print_dataset_overview(df)
    print_schema(df)
    print_missing_values(df)
    print_numeric_summary(df)
    print_countries(df)

    print("\nEDA complete.")


if __name__ == "__main__":
    main()
