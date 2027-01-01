# Handover

What this project is, how it fits together and what to watch for. Last updated 29 December 2026.

## In one paragraph

A finished internship report on what imported LNG costs Bangladesh, with the data and six models behind it. The report is frozen at 7 November 2026. Around it sit two things that keep moving: a dashboard with a "Latest prices" panel, and a monthly job that updates that panel and looks for new cargo approvals. The [README](README.md) holds the findings, the sources and the steps to run the models.

## Where things are

| Part | What it does |
|---|---|
| `report/` | The public report (PDF) and its figures. If the dashboard and the report differ, the report is right |
| `data/LNG_Cargo_Price_Log.xlsx` | The main dataset: one row per cargo approval |
| `data/assumptions.csv` | Every number shared by the models, with its source |
| `notebooks/` | `validate_data.py` checks the data; models 01 to 06 run in that order; `common.py` holds the shared loaders |
| `outputs/` | Results and charts the models write. Later models read earlier ones from here |
| `dashboards/lng_dashboard.html` | The dashboard: one file, with its figures typed into the page |
| `dashboards/live.js`, `data/live/` | The latest prices, written by the monthly job. Don't edit by hand |
| `api/now.js` | Small Vercel function for the daily Brent price and recent headlines. Works only on Vercel |
| `scripts/update_live.py`, `scripts/ai_monthly.py` | The monthly job: prices, then the change note and the cargo scout |

## What runs by itself

- **Every push:** `.github/workflows/ci.yml` runs the data check.
- **5th of each month, 06:00 UTC:** `.github/workflows/monthly-update.yml` updates the prices, commits to `main`, and opens an issue if it finds possible new cargoes. Pull before you push.
- **Publishing:** Vercel and GitHub Pages both publish from `main`, so anything merged goes live.

The job reads one key, `GEMINI_API_KEY`, from the repository's secrets. Without it the prices still update and the AI steps are skipped.

## Rules to keep

- Filter the Cargo Price Log, never sort it: the IDs are row numbers.
- A missing value stays blank and marked "not found". It is never estimated.
- The cargo scout only suggests. A person checks each item against its article before adding it to the log.
- Latest prices stay separate from the report: they never change `data/external/`, `outputs/` or the report's figures.
- Public data only.

## After re-running the models

The dashboard does not follow. Compare the figures typed in `dashboards/lng_dashboard.html` and the README with `outputs/`, and change them by hand.

## Known limits and open items

- An open issue titled "Cargo scout" means its items have not been reviewed yet.
- The data check passes with three reminders to look for newer approvals and prices. They are expected while the data stays frozen at the report's date.
