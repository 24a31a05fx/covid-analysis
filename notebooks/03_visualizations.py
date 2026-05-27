"""Generate final charts for the COVID-19 analysis."""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

CHART_STYLE = "seaborn-v0_8-whitegrid"
COLORS = [
    "#2563eb",
    "#dc2626",
    "#16a34a",
    "#f59e0b",
    "#7c3aed",
    "#0891b2",
    "#db2777",
    "#4b5563",
]


def millions_formatter(value: float, _: int) -> str:
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.0f}K"
    return f"{value:.0f}"


def load_inputs() -> tuple[pd.DataFrame, pd.DataFrame]:
    cleaned_path = DATA_DIR / "covid_cleaned.csv"
    latest_path = DATA_DIR / "covid_latest.csv"

    if not cleaned_path.exists() or not latest_path.exists():
        raise FileNotFoundError(
            "Cleaned data files are missing. Run notebooks/02_cleaning_analysis.py first."
        )

    df = pd.read_csv(cleaned_path, parse_dates=["date"])
    latest = pd.read_csv(latest_path)
    return df, latest


def save_daily_cases_chart(df: pd.DataFrame, latest: pd.DataFrame) -> None:
    top5 = latest.nlargest(5, "total_cases")["location"].tolist()
    fig, ax = plt.subplots(figsize=(12, 5))

    for index, country in enumerate(top5):
        country_df = df[df["location"] == country].copy()
        country_df["rolling_cases"] = (
            country_df["new_cases"].rolling(7, min_periods=1).mean()
        )
        ax.plot(
            country_df["date"],
            country_df["rolling_cases"],
            label=country,
            color=COLORS[index],
            linewidth=2,
        )

    ax.set_title("Daily new cases over time: top 5 countries", fontweight="bold", pad=15)
    ax.set_xlabel("Date")
    ax.set_ylabel("New cases, 7-day average")
    ax.legend(loc="upper left", framealpha=0.9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(millions_formatter))

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "01_daily_cases_top5.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_deaths_by_continent_chart(latest: pd.DataFrame) -> None:
    continent_deaths = latest.groupby("continent")["total_deaths"].sum().sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))

    bars = ax.barh(
        continent_deaths.index,
        continent_deaths.values,
        color=COLORS[: len(continent_deaths)],
        edgecolor="white",
        height=0.6,
    )

    for bar, value in zip(bars, continent_deaths.values):
        ax.text(
            bar.get_width() + continent_deaths.max() * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"{value / 1_000_000:.2f}M",
            va="center",
            fontsize=10,
        )

    ax.set_title("Total COVID-19 deaths by continent", fontweight="bold", pad=15)
    ax.set_xlabel("Total deaths")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(millions_formatter))
    ax.set_xlim(0, continent_deaths.max() * 1.18)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "02_deaths_by_continent.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_correlation_heatmap(latest: pd.DataFrame) -> None:
    columns = [
        "total_cases",
        "total_deaths",
        "case_fatality_rate",
        "cases_per_million",
        "vax_rate_pct",
        "gdp_per_capita",
    ]
    corr_matrix = latest[columns].corr(numeric_only=True)

    fig, ax = plt.subplots(figsize=(8, 6))
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
    sns.heatmap(
        corr_matrix,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdYlGn",
        center=0,
        linewidths=0.5,
        ax=ax,
        annot_kws={"size": 10},
    )
    ax.set_title("Correlation heatmap: key COVID-19 metrics", fontweight="bold", pad=15)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "03_correlation_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_gdp_vaccination_chart(latest: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(9, 6))

    ax.scatter(
        latest["gdp_per_capita"],
        latest["vax_rate_pct"],
        s=latest["population"] / 1_000_000 * 0.8 + 60,
        c=range(len(latest)),
        cmap="tab20",
        alpha=0.85,
        edgecolors="white",
        linewidth=0.8,
    )

    for row in latest.itertuples(index=False):
        ax.annotate(
            row.location,
            (row.gdp_per_capita, row.vax_rate_pct),
            textcoords="offset points",
            xytext=(6, 3),
            fontsize=8,
            color="#333333",
        )

    if latest["vax_rate_pct"].nunique(dropna=True) > 1:
        coefficients = np.polyfit(latest["gdp_per_capita"], latest["vax_rate_pct"], 1)
        trend = np.poly1d(coefficients)
        x_line = np.linspace(
            latest["gdp_per_capita"].min(),
            latest["gdp_per_capita"].max(),
            100,
        )
        ax.plot(x_line, trend(x_line), "--", color="#dc2626", linewidth=1.5)

    ax.set_title("GDP per capita and vaccination rate", fontweight="bold", pad=15)
    ax.set_xlabel("GDP per capita (USD)")
    ax.set_ylabel("Fully vaccinated (%)")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda value, _: f"${value / 1000:.0f}K"))

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "04_gdp_vs_vaccination.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_monthly_cases_heatmap(df: pd.DataFrame, latest: pd.DataFrame) -> None:
    top8 = latest.nlargest(8, "total_cases")["location"].tolist()
    top_country_data = df[df["location"].isin(top8)].copy()
    top_country_data["year_month"] = top_country_data["date"].dt.to_period("M")

    monthly = (
        top_country_data.groupby(["location", "year_month"])["new_cases"]
        .sum()
        .reset_index()
    )
    pivot = monthly.pivot(index="location", columns="year_month", values="new_cases").fillna(0)

    fig, ax = plt.subplots(figsize=(16, 5))
    sns.heatmap(
        pivot / 1_000,
        cmap="YlOrRd",
        ax=ax,
        linewidths=0,
        cbar_kws={"label": "New cases (thousands)"},
    )
    ax.set_title("Monthly new cases: top 8 countries", fontweight="bold", pad=15)
    ax.set_xlabel("Month")
    ax.set_ylabel("")

    for index, label in enumerate(ax.get_xticklabels()):
        if index % 6 != 0:
            label.set_visible(False)

    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "05_monthly_heatmap.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    print("COVID-19 data analysis: visualizations")
    print("=" * 39)

    plt.style.use(CHART_STYLE)
    sns.set_palette(COLORS)
    OUTPUT_DIR.mkdir(exist_ok=True)

    df, latest = load_inputs()
    chart_builders = [
        ("01_daily_cases_top5.png", lambda: save_daily_cases_chart(df, latest)),
        ("02_deaths_by_continent.png", lambda: save_deaths_by_continent_chart(latest)),
        ("03_correlation_heatmap.png", lambda: save_correlation_heatmap(latest)),
        ("04_gdp_vs_vaccination.png", lambda: save_gdp_vaccination_chart(latest)),
        ("05_monthly_heatmap.png", lambda: save_monthly_cases_heatmap(df, latest)),
    ]

    for filename, builder in chart_builders:
        builder()
        print(f"Saved outputs/{filename}")

    print("\nVisualization export complete.")


if __name__ == "__main__":
    main()
