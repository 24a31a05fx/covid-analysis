"""Clean the raw COVID-19 data and create country-level metrics."""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "owid-covid-data.csv"
CLEANED_DATA_PATH = PROJECT_ROOT / "data" / "covid_cleaned.csv"
LATEST_DATA_PATH = PROJECT_ROOT / "data" / "covid_latest.csv"


def load_raw_data() -> pd.DataFrame:
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw data file not found: {RAW_DATA_PATH}")

    return pd.read_csv(RAW_DATA_PATH, parse_dates=["date"])


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    count_columns = [
        "new_cases",
        "new_deaths",
        "people_vaccinated",
        "people_fully_vaccinated",
    ]
    for column in count_columns:
        cleaned[column] = cleaned[column].fillna(0).clip(lower=0)

    return cleaned


def build_latest_snapshot(df: pd.DataFrame) -> pd.DataFrame:
    latest = (
        df.sort_values(["location", "date"])
        .groupby("location", as_index=False)
        .tail(1)
        .reset_index(drop=True)
    )

    latest["case_fatality_rate"] = (
        latest["total_deaths"] / latest["total_cases"] * 100
    ).round(2)
    latest["cases_per_million"] = (
        latest["total_cases"] / latest["population"] * 1_000_000
    ).round(0)
    latest["vax_rate_pct"] = (
        latest["people_fully_vaccinated"] / latest["population"] * 100
    ).round(1)

    return latest


def print_top_cases(latest: pd.DataFrame) -> None:
    top_cases = latest.nlargest(10, "total_cases")[
        ["location", "total_cases", "total_deaths", "case_fatality_rate"]
    ].copy()

    top_cases["total_cases"] = top_cases["total_cases"].map("{:,.0f}".format)
    top_cases["total_deaths"] = top_cases["total_deaths"].map("{:,.0f}".format)
    top_cases.index = range(1, len(top_cases) + 1)

    print("\nTop countries by total cases")
    print("-" * 28)
    print(top_cases.to_string())


def print_continent_summary(latest: pd.DataFrame) -> None:
    summary = latest.groupby("continent").agg(
        countries=("location", "count"),
        total_cases=("total_cases", "sum"),
        total_deaths=("total_deaths", "sum"),
        avg_vax_rate=("vax_rate_pct", "mean"),
    )
    summary["avg_vax_rate"] = summary["avg_vax_rate"].round(1)
    summary["total_cases"] = summary["total_cases"].map("{:,.0f}".format)
    summary["total_deaths"] = summary["total_deaths"].map("{:,.0f}".format)

    print("\nContinent summary")
    print("-" * 17)
    print(summary.to_string())


def print_correlation_summary(latest: pd.DataFrame) -> None:
    columns = [
        "gdp_per_capita",
        "vax_rate_pct",
        "case_fatality_rate",
        "cases_per_million",
    ]
    corr = latest[columns].corr(numeric_only=True).round(2)

    print("\nCorrelation matrix")
    print("-" * 18)
    print(corr.to_string())

    gdp_vax_corr = corr.loc["gdp_per_capita", "vax_rate_pct"]
    if pd.isna(gdp_vax_corr):
        print(
            "\nGDP and vaccination correlation is not available because "
            "vaccination rates do not vary in this sample."
        )
    else:
        print(f"\nGDP and vaccination correlation: {gdp_vax_corr}")


def main() -> None:
    print("COVID-19 data analysis: cleaning and metrics")
    print("=" * 45)

    raw = load_raw_data()
    cleaned = clean_data(raw)
    latest = build_latest_snapshot(cleaned)

    CLEANED_DATA_PATH.parent.mkdir(exist_ok=True)
    cleaned.to_csv(CLEANED_DATA_PATH, index=False)
    latest.to_csv(LATEST_DATA_PATH, index=False)

    print(f"Cleaned rows: {len(cleaned):,}")
    print(f"Countries in latest snapshot: {latest['location'].nunique():,}")
    print_top_cases(latest)
    print_continent_summary(latest)
    print_correlation_summary(latest)
    print("\nSaved data/covid_cleaned.csv and data/covid_latest.csv.")


if __name__ == "__main__":
    main()
