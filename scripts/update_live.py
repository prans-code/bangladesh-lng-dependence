"""Monthly 'Latest prices' update for the dashboard.

Downloads the newest public prices and runs them through the report's own formulas.
It never changes the report's inputs in data/external/ or any model output: the report
stays as it was on 7 November 2026. Everything it writes is separate and clearly labelled:

  data/live/prices_monthly.csv   latest monthly prices (Brent, European gas TTF, Henry Hub, LNG Japan)
  data/live/latest.json          this month's figures, with sources (read by the change note)
  dashboards/live.js             the same figures for the dashboard's 'Latest prices' panel

Sources (no key needed):
  FRED, Brent crude oil, monthly (MCOILBRENTEU): https://fred.stlouisfed.org/series/MCOILBRENTEU
  World Bank Commodity Price Data (Pink Sheet), monthly workbook
Formulas, all from the report (data/assumptions.csv and outputs/model1_gas_link.csv):
  contract price = QatarEnergy 2026 slope x Brent averaged over the previous three months
  expected spot price = intercept + slope x TTF (+ war effect in war months)  [Model 1]
  a year's bill = 40 QatarEnergy-2017 + 16 OQ + 30 new-2026 contract cargoes + 23 spot cargoes  [current plan]
  loss on gas = bill in taka - gas volume x average sale price  [Model 3 accounting]

Run:  python scripts/update_live.py          (add --offline to rebuild from data/live without downloading)
"""
import io
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "data" / "live"
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MCOILBRENTEU"
PINK_URL = ("https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
            "related/CMO-Historical-Data-Monthly.xlsx")
PINK_COLS = {"Crude oil, Brent": "brent_wb", "Natural gas, Europe": "ttf",
             "Natural gas, US": "henry_hub", "Liquefied natural gas, Japan": "lng_japan"}

A = pd.read_csv(ROOT / "data" / "assumptions.csv").set_index("name")["value"]
G = pd.read_csv(ROOT / "outputs" / "model1_gas_link.csv").set_index("item")["value"]
num = lambda k: float(A[k])

# report figures the live numbers are compared with (Model 2 central, FY2026-27, current plan; report run 7 Nov 2026)
REPORT_BILL_FY27_USD_M = 4959
SALE_PRICE_TK_M3 = 23.9      # average gas sale price, FY2026-27 Q1 (TBS, 23 Sep 2026), as in the report's calculator
POP = 169.83e6               # 2022 census, adjusted, as in the dashboard
PLAN = {"q17": 40, "oq": 16, "n26": 30, "spot": 23}


def get(url, timeout=90, agent="lng-dashboard-updater/1.0"):
    """Download a URL. With agent=None, Python's own name is sent instead."""
    headers = {"Accept": "*/*"}
    if agent:
        headers["User-Agent"] = agent
    req = urllib.request.Request(url, headers=headers)
    return urllib.request.urlopen(req, timeout=timeout).read()


def download():
    # FRED leaves requests with a custom name hanging; the World Bank refuses Python's own name.
    fred = pd.read_csv(io.BytesIO(get(FRED_URL, agent=None)))
    fred.columns = ["month", "brent_fred"]
    fred["month"] = pd.to_datetime(fred["month"]).dt.strftime("%Y-%m")
    fred["brent_fred"] = pd.to_numeric(fred["brent_fred"], errors="coerce")

    raw = pd.read_excel(io.BytesIO(get(PINK_URL, 180)), sheet_name="Monthly Prices", header=None)
    updated = next((str(v).replace("Updated on ", "") for v in raw[0].head(8) if "Updated on" in str(v)), "unknown")
    hdr = raw.iloc[4].tolist()
    cols = {i: PINK_COLS[h] for i, h in enumerate(hdr) if h in PINK_COLS}
    if len(cols) != len(PINK_COLS):
        sys.exit(f"Pink Sheet layout changed: found {list(cols.values())}. Nothing written.")
    pink = raw.iloc[6:, [0, *cols]].copy()
    pink.columns = ["month", *cols.values()]
    pink = pink[pink["month"].astype(str).str.match(r"^\d{4}M\d{2}$")]
    pink["month"] = pink["month"].str.replace("M", "-")
    for c in cols.values():
        pink[c] = pd.to_numeric(pink[c], errors="coerce")

    df = pink.merge(fred, on="month", how="outer").sort_values("month")
    df = df[df["month"] >= "2018-01"].reset_index(drop=True)
    LIVE.mkdir(parents=True, exist_ok=True)
    df.to_csv(LIVE / "prices_monthly.csv", index=False)
    (LIVE / "SOURCE.txt").write_text(
        f"Downloaded {date.today().day} {date.today():%B %Y} by scripts/update_live.py.\n"
        f"Brent: FRED MCOILBRENTEU ({FRED_URL}).\n"
        f"Gas prices: World Bank Pink Sheet monthly workbook ({PINK_URL}), workbook 'Updated on {updated}'.\n"
        "Brent uses FRED where published, else the World Bank value for the same month.\n"
        "Not used by the report or its models.\n", encoding="utf-8")
    return updated


def compute(updated):
    df = pd.read_csv(LIVE / "prices_monthly.csv")
    df["brent"] = df["brent_fred"].fillna(df["brent_wb"])
    df = df.dropna(subset=["brent", "ttf"]).reset_index(drop=True)
    last = df.iloc[-1]
    month = pd.Timestamp(last["month"] + "-01")

    # contract price for delivery in the month after the latest data: previous three months' Brent
    brent3 = df["brent"].iloc[-3:].mean()
    q17 = num("qatar_2017_slope") * brent3 + num("qatar_2017_const")
    oq = num("oq_new_slope") * brent3 + num("oq_new_const")
    n26 = num("qatar_2026_slope") * brent3
    war = month >= pd.Timestamp(A["shock_date"])
    spot = G["intercept"] + G["ttf_slope"] * last["ttf"] + (G["war_effect"] if war else 0.0)

    sz_lt, sz_sp, fx = num("cargo_mmbtu_longterm"), num("cargo_mmbtu_spot"), num("fx_bdt_per_usd")
    bill = sz_lt * (PLAN["q17"] * q17 + PLAN["oq"] * oq + PLAN["n26"] * n26) + PLAN["spot"] * sz_sp * spot
    m3 = (sz_lt * (PLAN["q17"] + PLAN["oq"] + PLAN["n26"]) + sz_sp * PLAN["spot"]) * num("m3_per_mmbtu")
    loss_cr = (bill * fx - m3 * SALE_PRICE_TK_M3) / 1e7
    tail = df.tail(24)

    out = {
        "updated": date.today().isoformat(),
        "data_month": last["month"],
        "pink_sheet_updated": updated,
        "brent": round(float(last["brent"]), 2),
        "brent_source": "FRED" if pd.notna(last["brent_fred"]) else "World Bank",
        "brent_3m": round(float(brent3), 2),
        "ttf": round(float(last["ttf"]), 2),
        "henry_hub": round(float(last["henry_hub"]), 2) if pd.notna(last["henry_hub"]) else None,
        "lng_japan": round(float(last["lng_japan"]), 2) if pd.notna(last["lng_japan"]) else None,
        "contract_price": round(float(n26), 2),
        "spot_price": round(float(spot), 2),
        "war_markup_applied": bool(war),
        "spot_premium": round(float(spot - n26), 2),
        "bill_usd_m": round(bill / 1e6),
        "report_bill_usd_m": REPORT_BILL_FY27_USD_M,
        "loss_tk_crore": round(loss_cr / 100) * 100,
        "household4_bill_tk": round(bill * fx / POP * 4 / 10) * 10,
        "series": {"month": tail["month"].tolist(), "brent": tail["brent"].round(2).tolist(),
                   "ttf": tail["ttf"].round(2).tolist()},
    }
    (LIVE / "latest.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    js = ("/* Written by scripts/update_live.py. Not part of the report. */\n"
          f"window.LIVE={json.dumps(out, separators=(',', ':'))};\n")
    (ROOT / "dashboards" / "live.js").write_text(js, encoding="utf-8")
    return out


if __name__ == "__main__":
    upd = "see data/live/SOURCE.txt"
    if "--offline" not in sys.argv:
        upd = download()
    o = compute(upd)
    print(f"Latest data month {o['data_month']}: Brent US${o['brent']}, TTF US${o['ttf']}; "
          f"expected spot US${o['spot_price']}, contract US${o['contract_price']}; "
          f"a year's bill US${o['bill_usd_m']:,} m (report FY2026-27 central US${o['report_bill_usd_m']:,} m).")
