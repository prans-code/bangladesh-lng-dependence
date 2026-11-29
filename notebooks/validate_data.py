"""Data checks run before the models (run_all_models.bat calls this first).

FAIL = a problem that would make a result wrong (models do not run).
WARN = something to look at (models still run).
Plain-language report; exit code 1 if any FAIL.
"""
import sys, datetime as dt
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXT = DATA / "external"
TODAY = pd.Timestamp(dt.date.today())
fails, warns, oks = [], [], []

def check(cond, msg, level="FAIL"):
    if cond:
        oks.append(msg)
    else:
        (fails if level == "FAIL" else warns).append(msg)

# 1. Cargo Price Log
log = pd.read_excel(DATA / "LNG_Cargo_Price_Log.xlsx", sheet_name="Cargo Log")
log = log[log["Supplier"].notna()].copy()
check(log["ID"].notna().all(), "Cargo Log: every row has an ID (if this fails, open and re-save the Excel so its formulas are calculated)")
check(log["Source link"].notna().all(), "Cargo Log: every row has a source link")
p = pd.to_numeric(log["Price (US$/MMBtu)"], errors="coerce")
bad = log.loc[p.notna() & ~p.between(1, 60), "ID"].tolist()
check(not bad, f"Cargo Log: all prices between US$1 and US$60 per MMBtu{'' if not bad else ' - check IDs ' + str(bad)}")
n = pd.to_numeric(log["No. of cargoes"], errors="coerce")
bad = log.loc[n.notna() & ~n.between(1, 40), "ID"].tolist()
check(not bad, f"Cargo Log: cargo counts between 1 and 40{'' if not bad else ' - check IDs ' + str(bad)}")
d = pd.to_datetime(log["Date"], errors="coerce")
nodate = log.loc[d.isna() & log["Delivery window"].isna(), "ID"].tolist()
check(not nodate, f"Cargo Log: every row has an approval date or a delivery window{'' if not nodate else ' - check IDs ' + str(nodate)}")
key = log.assign(_d=d)[p.notna()]
dups = key[key.duplicated(subset=["_d", "Supplier", "Price (US$/MMBtu)"], keep=False) & key["_d"].notna()]["ID"].tolist()
check(not dups, f"Cargo Log: no repeated row (same date, supplier and price){'' if not dups else ' - check IDs ' + str(dups)}", "WARN")
last = d.max()
check((TODAY - last).days <= 45, f"Cargo Log: latest approval {last:%d %b %Y} is within 45 days (look for newer purchase-committee approvals if not)", "WARN")
corr = DATA / "cargo_log_corrections_2026-10-11.csv"
if corr.exists():
    c = pd.read_csv(corr, dtype=str)
    unknown = sorted(set(c["id"]) - set(log["ID"].astype(int).astype(str)))
    check(not unknown, f"Corrections file: every corrected ID exists in the Cargo Log{'' if not unknown else ' - missing ' + str(unknown)}")
    check(c["source_url"].notna().all(), "Corrections file: every correction has a source link")

# 2. Every sourced table carries a source on every row with a value
for f in ["assumptions.csv", "gas_cost_price_volume.csv", "subsidies_reported.csv", "drilling_results.csv",
          "alternatives_inputs.csv", "arrears_financing.csv", "peer_pakistan_spot.csv", "gas_by_sector_hcu.csv"]:
    t = pd.read_csv(DATA / f)
    src = [col for col in t.columns if col.lower() in ("source", "source_name")]
    vcol = [col for col in t.columns if col.lower() in ("value", "tk_crore", "price_low")]
    if src and vcol:
        missing = t[t[vcol[0]].notna() & t[src[0]].isna()]
        check(missing.empty, f"{f}: every value has a source{'' if missing.empty else f' - {len(missing)} rows without one'}")

pk = pd.read_csv(DATA / "peer_pakistan_spot.csv")
check((pk["price_low"] <= pk["price_high"]).all(), "Pakistan peer file: low price never above high price")

# 3. Freshness of official series
def last_month(series):
    return pd.to_datetime(series, errors="coerce").max()
fred = pd.read_csv(EXT / "brent_monthly_FRED_MCOILBRENTEU.csv")
pink = pd.read_csv(EXT / "worldbank_pinksheet_gas_monthly.csv")
for name, s, limit in [("Brent (FRED)", fred.iloc[:, 0], 75), ("World Bank Pink Sheet", pink["month"], 75)]:
    lm = last_month(s)
    check((TODAY - lm).days <= limit, f"{name}: latest month {lm:%b %Y} is recent (refresh if a newer month is published)", "WARN")

# Report
print("DATA CHECKS", TODAY.strftime("%d %b %Y"))
for m in oks: print("  OK   ", m)
for m in warns: print("  WARN ", m)
for m in fails: print("  FAIL ", m)
print(f"{len(oks)} passed, {len(warns)} to look at, {len(fails)} failed")
sys.exit(1 if fails else 0)
