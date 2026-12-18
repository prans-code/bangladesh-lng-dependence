# The Cost of LNG Dependence and the US Trade Link

**A Quantitative Analysis of Bangladesh's Energy Imports, Subsidy Burden and US–Bangladesh Trade — An AmCham Bangladesh Perspective**

BBA internship report by Prangon Sarwar, Institute of Business Administration (IBA), University of Dhaka. Internship at the American Chamber of Commerce in Bangladesh (AmCham Bangladesh), 1 September – 28 October 2026. Report submitted 16 November 2026; data last refreshed 7 November 2026.

**[Read the full report (PDF)](report/LNG_Internship_Report_Prangon_Sarwar_public.pdf)** · **[Open the interactive dashboard](https://bangladesh-lng-dependence.vercel.app/)**

The Vercel site adds the latest daily Brent oil price and the last two weeks of Bangladesh LNG headlines to the Latest prices panel, fetched when you open it. Mirror without those: [GitHub Pages](https://prans-code.github.io/bangladesh-lng-dependence/dashboards/lng_dashboard.html). The live panels run as small Vercel functions (in `api/`), so they only appear on the Vercel site; on GitHub Pages or a local copy the rest of the page works and those panels stay hidden.

After March 2026, the spot price Bangladesh paid for LNG rose by US$6.29/MMBtu relative to the contract price, and the FY2029–30 import bill ranges from US$3.0 bn to US$6.4 bn depending on the oil price. Six models built on public data show where the exposure sits.

![Spot versus long-term LNG price premium](outputs/figures/model1_chart.png)
![LNG import bill under oil-price scenarios](outputs/figures/model2_scenarios.png)
![Subsidy gap](outputs/figures/model3_subsidy.png)

Bangladesh buys liquefied natural gas (LNG: natural gas cooled to a liquid so it can be shipped) to make up for falling domestic gas. This repository holds the report, the data and the code behind it. Six models, built only from public data, estimate what LNG costs Bangladesh, how that cost moves with oil prices and with the mix of contract, spot and US-sourced cargoes, what it means for the government's subsidy bill, and how US LNG fits into US–Bangladesh trade.

## Central question

How sensitive are Bangladesh's LNG import bill and subsidy burden to oil prices and to the mix of long-term, spot and US-sourced supply, and what does that mean for US–Bangladesh trade and AmCham's members?

A few terms used below:

- **Spot cargo:** a single shipment bought at the going market price, as opposed to a **long-term (contract) cargo** priced by a formula linked to the Brent oil price.
- **MMBtu:** million British thermal units, the standard unit for pricing gas.
- **War period:** from 1 March 2026, after the US–Israel war on Iran began (28 February 2026) and shipping through the Strait of Hormuz was disrupted.
- **TTF / Henry Hub:** the main European and US gas price benchmarks.

## The six models and key findings

Figures are from the final model run of 7 November 2026 (October 2026 prices). The report explains each one, with its limits.

| # | Model | Key finding |
| --- | --- | --- |
| 1 | Spot vs long-term LNG cost, before vs from March 2026 | The spot premium over the contract price rose by US$6.29/MMBtu (95% range 3.64–9.11; p < 0.001). On 32 priced war-period cargoes the total premium over contract was about US$926 m, of which the war increment was about US$655 m. War effect beyond world gas prices (2020–26): US$4.74 (2.66–6.81); check on 2023–26: US$3.07. |
| 2 | LNG bill under low / central / high oil-price scenarios to FY2029–30 | FY2029–30 bill: US$3.0 bn (low), US$3.6 bn (central), US$6.4 bn (high = the observed war peak, Brent US$125, October 2026). Gunvor USA's 10 Henry Hub-linked cargoes a year save US$78 m (central) or US$636 m (crisis). |
| 3 | Power and gas subsidy gap (gap accounting) | In FY2024–25 the subsidy covered about 54% of the gap between the cost of gas and its sale price. The projected LNG import loss (LNG only, a separate measure) for FY2029–30, central oil case, is Tk 22,000–32,900 crore depending on the taka exchange rate. |
| 4 | US trade link: US-origin LNG vs purchases from US companies | US LNG covered 6.4% of the 2025 US goods trade deficit with Bangladesh; the pledged energy purchases would cover about 14%. |
| 5 | Domestic gas well vs imported LNG (payback) | A typical domestic well's gas costs US$2.95/MMBtu; US$10.37 in the harshest stress case, still below low-oil spot LNG (US$10.52). |
| 6 | Gas demand and the alternatives to LNG (coal, solar) | The gas shortfall of about 1,460 mmcfd equals about 170 cargoes a year (US$9.0 bn at the 2027 central spot price), far beyond the terminals' spare room of about 8 cargoes. Signed solar costs 7.8 US cents/kWh against 8.3–11.4 US cents for LNG fuel at the long-run central spot price. |

## Repository layout

```
report/
  LNG_Internship_Report_Prangon_Sarwar_public.pdf   the full report (signature images removed)
  figures/                                          the report's figures (Figures 3.1, 5.1–5.7)
notebooks/
  common.py                       shared loaders (assumptions, prices, Cargo Price Log with sourced fixes)
  validate_data.py                data checks run before the models
  01_model1_spot_vs_longterm.ipynb
  02_model2_oil_scenarios.ipynb
  03_model3_subsidy_gap.ipynb
  04_model4_us_trade_link.ipynb
  05_model5_drilling_payback.ipynb
  06_model6_demand_alternatives.ipynb
data/
  LNG_Cargo_Price_Log.xlsx        master dataset: one row per cargo approval (filter it, never sort it: IDs are row numbers)
  assumptions.csv                 every shared number used by the models, with its source
  *.csv                           compiled datasets (subsidies, gas cost and volume, drilling, alternatives, US companies, and more)
  external/                       official price and trade series (World Bank, FRED, EIA, US Census), with source notes
  audit_trail/                    record of every change merged into the Cargo Price Log, with old values and sources
  sweep/                          evidence tables from the October 2026 source sweep (raw third-party files not included)
outputs/                          model results (CSV) and charts (outputs/figures)
dashboards/lng_dashboard.html     interactive dashboard (see note below)
dashboards/live.js                latest-prices figures for the dashboard (written by scripts/update_live.py)
data/live/                        latest monthly prices downloaded for the dashboard (not used by the report)
scripts/update_live.py            monthly latest-prices update
scripts/ai_monthly.py             monthly AI change note and cargo scout (Google Gemini)
requirements.txt                  Python packages
setup_windows.bat, run_all_models.bat, open_notebooks.bat   one-click Windows helpers
```

**Dashboard note:** the dashboard was first built in October 2026 and updated on 5 December 2026 to the figures of the final model run (data to 7 November 2026). If any figure differs, the report is the reference.

## How to run

The models run in order: 1, then 2, then 3, 4, 5 and 6 (later models read earlier models' results from `outputs/`). Models 1 and 4 try to refresh some public series online (FRED Brent oil price, US Census trade), so an internet connection helps.

### Windows (one click)

1. Install Python 3.12 from https://www.python.org/downloads/. On the first screen, tick **Add python.exe to PATH**, then click **Install Now**.
2. Download this repository and open its folder in File Explorer.
3. Double-click `setup_windows.bat`. Wait until it says "Setup finished", then press any key.
4. Double-click `run_all_models.bat`. It checks the data, then runs Models 1 to 6 and prints OK or FAILED for each. Charts are refreshed in `outputs\figures`. Details go to `run_log.txt`.
5. To read a model, double-click `open_notebooks.bat` and click a notebook in the browser tab that opens.

To change an assumption, edit `data/assumptions.csv` and run step 4 again.

### macOS or Linux (terminal)

Needs Python 3.12 or later. In a terminal, from this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python notebooks/validate_data.py            # data check: expect "0 failed"
cd notebooks
for n in 01_model1_spot_vs_longterm 02_model2_oil_scenarios 03_model3_subsidy_gap \
         04_model4_us_trade_link 05_model5_drilling_payback 06_model6_demand_alternatives; do
  python -m nbconvert --to notebook --execute --inplace "$n.ipynb" && echo "OK $n"
done
jupyter notebook                             # to read the notebooks
```

Charts are refreshed in `outputs/figures`. The same steps work in Windows PowerShell if you prefer them to the `.bat` files.

### Latest prices (dashboard panel)

The dashboard's "Latest prices" panel runs each month's newest oil and gas prices through the report's own formulas (contract price, expected spot price, a year's bill, the loss on gas). It is **not part of the report**: it never changes `data/external/`, the model outputs or the report's figures.

To update it by hand, run `python scripts/update_live.py`. It downloads Brent oil prices from FRED and gas prices from the World Bank Pink Sheet (no key needed), then writes `data/live/` and `dashboards/live.js`.

### Monthly automation and AI helpers

A GitHub job (`.github/workflows/monthly-update.yml`) runs on the 5th of each month, or by hand from the repository's **Actions** tab:

1. `scripts/update_live.py` refreshes the latest prices (above).
2. `scripts/ai_monthly.py` uses Google Gemini (free tier):
   - **Change note:** two or three plain sentences on what changed since last month, shown in the panel. Every number in the note must match a computed figure; otherwise a fixed sentence is used.
   - **Cargo scout:** reads Google News headlines for government approvals to buy LNG cargoes made after the latest one in the Cargo Price Log, and lists them with links in `data/live/cargo_scout.md`. It **never edits the log**: each item must be checked against its source and added by hand.
3. The job saves the updated panel and opens a GitHub issue with the cargo list, so GitHub emails it to the repository owner.

The Gemini key is read from the `GEMINI_API_KEY` environment variable (a repository secret on GitHub); it is never stored in the code. Without the key, the AI steps are skipped and the prices still update.

### Any system (pip and Jupyter)

```
python -m venv .venv
.venv\Scripts\activate          (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python notebooks/validate_data.py
jupyter notebook notebooks
```

Then open and run the notebooks in order, 01 to 06.

## Data note

- **Public data only.** No AmCham confidential information, no member-company data and no interviews were used.
- **Missing values are left blank and marked "not found", never estimated.**
- Every figure carries a source; where sources disagree, the conflict is recorded rather than resolved by guessing.
- The datasets in `data/` were compiled from public sources: official statistics (World Bank, US EIA, US Census Bureau, FRED, Bangladesh's Hydrocarbon Unit, Bangladesh Bank) and news reports of government purchase approvals.

## Third-party sources (not included)

The original third-party documents used during research are **not** in this repository, because they belong to their publishers. They are listed here so anyone can obtain them. Links are given only where the project files record them; otherwise the publisher and title are given.

**None of the notebooks reads these files directly.** The figures taken from them are already entered, with their sources, in the CSV files in `data/` (for example `arrears_financing.csv`, `alternatives_inputs.csv` and `data/external/worldbank_pinksheet_gas_monthly.csv`). You need these documents only to check figures against the originals. If you download them, the project's notes expect them in `data/sweep/raw/`.

**International Monetary Fund (IMF)**
- IMF Country Report No. 25/150, *Bangladesh: Third and Fourth Reviews Under the Extended Credit Facility Arrangement and the Arrangement Under Extended Fund Facility…* (2025): https://www.elibrary.imf.org/view/journals/002/2025/150/article-A001-en.xml
- IMF Country Report No. 26/24, *Bangladesh: 2025 Article IV Consultation — Press Release; Staff Report; and Statement by the Executive Director for Bangladesh* (2026): https://www.elibrary.imf.org/view/journals/002/2026/024/article-A001-en.xml

**World Bank (Commodity Markets; landing page https://www.worldbank.org/en/research/commodity-markets)**
- Commodity Price Data (The Pink Sheet), monthly historical prices workbook, `CMO-Historical-Data-Monthly.xlsx` (copies of October and November 2026): https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx
- Commodity Markets Outlook, April 2026 forecasts (`CMO-April-2026-Forecasts.pdf`): https://thedocs.worldbank.org/en/doc/f3138644a1e8e2bb631399ae11d6c408-0050012026/related/CMO-April-2026-Forecasts.pdf
- Commodity Markets Outlook, October 2026 forecasts (`CMO-October-2026-Forecasts.pdf`)
- Pink Sheet, September 2026 and November 2026 editions (`CMO-Pink-Sheet-September-2026.pdf`, `CMO-Pink-Sheet-November-2026.pdf`)

**GIIGNL (International Group of Liquefied Natural Gas Importers)**
- GIIGNL Annual Report 2025: https://giignl-documents.s3.fr-par.scw.cloud/public/ar-2025-annual-report.pdf
- GIIGNL Annual Report 2026: https://giignl-documents.s3.fr-par.scw.cloud/public/ar-2026-annual-report.pdf

**IEEFA (Institute for Energy Economics and Financial Analysis)**
- *Fixing Bangladesh's Power Sector* (December 2024): https://ieefa.org/sites/default/files/2024-12/Fixing%20Bangladesh%E2%80%99s%20Power%20Sector_Dec2024.pdf
- *Industrial energy efficiency to curb Bangladesh's LNG demand growth* (May 2024): https://ieefa.org/sites/default/files/2024-05/Industrial%20energy%20efficiency%20to%20curb%20Bangladesh%27s%20LNG%20demand%20growth_May24_final.pdf

**Bangladesh Power Development Board (BPDB)**
- BPDB Annual Report 2024–25 (downloaded by hand from BPDB; publisher and title only)

**Excelerate Energy, Inc. — filings with the US Securities and Exchange Commission (SEC EDGAR, company CIK 0001888447)**
- Filing for the period ending 31 December 2025 (annual report, Form 10-K): https://www.sec.gov/Archives/edgar/data/1888447/000119312526078407/ee-20251231.htm
- Filing for the period ending 31 March 2026: https://www.sec.gov/Archives/edgar/data/1888447/000119312526212193/ee-20260331.htm
- Filing for the period ending 30 June 2026: https://www.sec.gov/Archives/edgar/data/1888447/000119312526338466/ee-20260630.htm
- Filings for the periods ending 31 December 2024, 30 June 2025 and 30 September 2025 (available on SEC EDGAR under the same company)

## Author

Prangon Sarwar, BBA, Institute of Business Administration (IBA), University of Dhaka. Internship at AmCham Bangladesh, 2026.

The views in this report and repository are the author's own and do not represent those of AmCham Bangladesh or IBA, University of Dhaka.

## Licence

The code is released under the MIT licence (see `LICENSE`). Data taken from third-party public sources keeps its publishers' own terms.
