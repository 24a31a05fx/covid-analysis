# COVID-19 Global Data Analysis

This project analyzes a country-level COVID-19 dataset using Python, pandas,
matplotlib, and seaborn. The pipeline performs a basic exploratory review,
cleans the raw data, creates summary metrics, and exports a small set of charts
for reporting.

## Questions

The analysis focuses on three questions:

1. Which countries in the sample recorded the highest total case counts?
2. How are deaths distributed across continents in this dataset?
3. What patterns appear in case timelines and vaccination coverage?

## Dataset

The source file is stored at `data/owid-covid-data.csv`.

Current sample:

- 15 countries
- 21,915 rows
- Date range: January 2020 to December 2023
- 11 columns covering cases, deaths, vaccination counts, population, continent,
  and GDP per capita

The repository includes derived CSV files in `data/` so the visualizations can
be inspected without rerunning every step.

## Project Structure

```text
covid-analysis/
├── data/
│   ├── owid-covid-data.csv
│   ├── covid_cleaned.csv
│   └── covid_latest.csv
├── notebooks/
│   ├── 01_eda.py
│   ├── 02_cleaning_analysis.py
│   └── 03_visualizations.py
├── outputs/
│   ├── 01_daily_cases_top5.png
│   ├── 02_deaths_by_continent.png
│   ├── 03_correlation_heatmap.png
│   ├── 04_gdp_vs_vaccination.png
│   └── 05_monthly_heatmap.png
├── README.md
├── requirements.txt
└── run_all.py
```

## Setup

Create a virtual environment if you want to keep dependencies isolated:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run

Run the full pipeline:

```bash
python run_all.py
```

Run individual stages:

```bash
python notebooks/01_eda.py
python notebooks/02_cleaning_analysis.py
python notebooks/03_visualizations.py
```

The generated charts are saved in `outputs/`.

## Outputs

- `01_daily_cases_top5.png`: daily new cases for the five countries with the
  highest total cases, using a 7-day rolling average
- `02_deaths_by_continent.png`: total deaths grouped by continent
- `03_correlation_heatmap.png`: correlations among selected case, death,
  vaccination, and GDP metrics
- `04_gdp_vs_vaccination.png`: GDP per capita compared with full vaccination
  rate, with bubble size based on population
- `05_monthly_heatmap.png`: monthly new cases for the eight countries with the
  highest total cases

## Notes

The vaccination rate is identical for all countries in the current sample, so
the GDP-vaccination correlation is not meaningful in this version of the data.
The code leaves that relationship visible in the chart, but avoids presenting a
trend line or conclusion where the sample does not support one.

## Tools Used

- Python
- pandas
- matplotlib
- seaborn
