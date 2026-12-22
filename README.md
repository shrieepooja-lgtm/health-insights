# Health Insights

An educational wellness analytics dashboard with a content-based activity recommender. It uses fictional daily records and user-selected preferences. It does not diagnose conditions, predict disease, or recommend medical treatment.

## Run on Windows

Install Python 3.12, open PowerShell in this folder, and run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

The browser opens the local app. No Gemini account or API key is needed.

## Test

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Features

- Filter eight fictional profiles by 7, 14, or 30 days.
- View average steps, sleep and activity, and chart daily metrics.
- See a descriptive least-squares trend for the selected metric.
- Rank general activities by goal, setting and available time using cosine similarity.
- Download the synthetic dataset as CSV from the app.

## Project structure

- `app.py` contains the Streamlit interface.
- `health_engine.py` generates reproducible records, calculates trends and ranks activities.
- `tests/` checks data, rankings and the interface.

## Demo in an interview

1. Change the sample profile and time window to compare trends.
2. Choose a chart metric and explain the fitted daily trend.
3. Open **Activity suggestions** and change the goal, setting and time available.
4. Open **Data & method** to show how the fictional data and rankings work.

## Scope and limitations

The records are entirely synthetic. Suggestions are general wellness ideas based only on preferences. They are unsuitable for clinical decisions. The trend describes the selected sample window and is not a forecast.

## Deploy to Streamlit Community Cloud

Create a GitHub repository and upload the **contents of this folder** to its root. In Streamlit Community Cloud, create an app from that repository and select `app.py` as the entry point. No API credentials are needed.
