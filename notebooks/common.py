"""Shared assumptions and data loaders for all LNG-Research notebooks.

Every model imports from here, so a number changed once (in data/assumptions.csv
or a correction file) flows through every model.
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
EXT = DATA / "external"
OUT = ROOT / "outputs"
FIG = OUT / "figures"

# ---------------------------------------------------------------- assumptions
_A = pd.read_csv(DATA / "assumptions.csv").set_index("name")


def A(name):
    """Return one assumption from data/assumptions.csv (number or date)."""
    v = _A.loc[name, "value"]
    try:
        return float(v)
    except ValueError:
        return pd.Timestamp(v)


CARGO_SPOT = A("cargo_mmbtu_spot")
CARGO_LT = A("cargo_mmbtu_longterm")
CARGO_ALL = A("cargo_mmbtu_all")
FX = A("fx_bdt_per_usd")
M3_PER_MMBTU = A("m3_per_mmbtu")
SHOCK = A("shock_date")
NEW_CONTRACT_START = A("new_contract_start")

# ---------------------------------------------------------------- prices
def brent_monthly(through="2030-12-01"):
    """Frozen monthly Brent (FRED copy in data/external). To update it, replace the CSV with a newer download from FRED."""
    b = pd.read_csv(EXT / "brent_monthly_FRED_MCOILBRENTEU.csv")
    b.columns = ["month", "brent"]
    b["month"] = pd.to_datetime(b["month"])
    b = b.set_index("month")["brent"].astype(float)
    b = b.reindex(pd.date_range(b.index.min(), through, freq="MS"))
    # months FRED has not yet published are filled from the World Bank Pink Sheet (same benchmark)
    wb = pinksheet()["brent_usd_bbl"]
    gap = b.isna() & b.index.isin(wb.index)
    b[gap] = wb.reindex(b.index)[gap]
    return b


def pinksheet():
    """World Bank Pink Sheet monthly gas and oil prices (LNG Japan, TTF, Henry Hub, Brent)."""
    p = pd.read_csv(EXT / "worldbank_pinksheet_gas_monthly.csv")
    p["month"] = pd.to_datetime(p["month"])
    return p.set_index("month")


def contract_prices(brent):
    """Long-term contract prices (US$/MMBtu) from a monthly Brent series, 3-month lagged average."""
    lag = brent.shift(1).rolling(3, min_periods=3).mean()
    out = pd.DataFrame(index=brent.index)
    out["brent_3m"] = lag
    out["qatar_2017"] = A("qatar_2017_slope") * lag + A("qatar_2017_const")
    out["qatar_2026"] = A("qatar_2026_slope") * lag
    out["oq_old"] = A("oq_old_slope") * lag + A("oq_old_const")
    out["oq_new"] = A("oq_new_slope") * lag + A("oq_new_const")
    out["excelerate"] = A("excelerate_slope") * lag + A("excelerate_const")
    # benchmark = the contract a new long-term cargo would be bought on at that date
    out["benchmark"] = np.where(out.index >= NEW_CONTRACT_START, out["qatar_2026"], out["qatar_2017"])
    return out

# ---------------------------------------------------------------- cargo log
_MON = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}


def _delivery_month(window, approval):
    if not isinstance(window, str):
        return pd.NaT
    m = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(20\d\d)?", window.lower())
    if not m:
        return pd.NaT
    mon = _MON[m.group(1)]
    if m.group(2):
        yr = int(m.group(2))
    elif pd.notna(approval):
        yr = approval.year + 1 if mon < approval.month - 2 else approval.year
    else:
        return pd.NaT
    return pd.Timestamp(yr, mon, 1)


AUDIT_COL = "Audit change (6 Oct 2026)"


def load_log(original=False):
    """Cargo Price Log (master Excel, sourced fixes merged on 6 Oct 2026), supplier names and delivery checks merged.

    original=True rebuilds the log as it stood before the 6 Oct 2026 merge (added rows dropped, old values
    restored from data/audit_trail/cargo_log_changes_2026-10-06.csv) - used only for robustness checks.
    Returns one row per log row (not per cargo). Adds: id (the Excel ID), audit_added, supplier_group, us_company,
    delivery_month (from the window, or approval month + median lead), direct_delivered, meeting.
    """
    log = pd.read_excel(DATA / "LNG_Cargo_Price_Log.xlsx", sheet_name="Cargo Log")
    log = log[log["Supplier"].notna()].copy()
    log.insert(0, "id", log.pop("ID").astype(int).astype(str))
    corr = DATA / "cargo_log_corrections_2026-10-11.csv"   # sourced updates of 11 Oct 2026, applied on load (not yet merged into the Excel)
    if corr.exists() and not original:
        for _, c in pd.read_csv(corr, dtype=str).iterrows():
            if c["field"] in log.columns and pd.notna(c["new_value"]):
                val = float(c["new_value"]) if c["field"] in ("Price (US$/MMBtu)", "No. of cargoes") else c["new_value"]
                log.loc[log["id"] == c["id"], c["field"]] = val
    log["audit_added"] = log[AUDIT_COL].fillna("").str.startswith("Added")
    if original:
        trail = pd.read_csv(DATA / "audit_trail" / "cargo_log_changes_2026-10-06.csv", dtype=str)
        log = log[~log["audit_added"]].copy()
        for _, c in trail[(trail["action"] == "corrected") & trail["row_id"].str.isdigit()].iterrows():
            val = c["old_value"]
            if c["field"] in ("Price (US$/MMBtu)", "No. of cargoes"):
                val = float(val) if pd.notna(val) else np.nan
            log.loc[log["id"] == c["row_id"], c["field"]] = val
    log["Date"] = pd.to_datetime(log["Date"], errors="coerce")
    # rows dated by delivery month (Date type "Delivery", e.g. IDs 1, 4, 5): the date is not an approval date
    by_delivery = log["Date type"].eq("Delivery")
    fill = by_delivery & log["Delivery window"].isna()
    log.loc[fill, "Delivery window"] = log.loc[fill, "Date"].dt.strftime("%b %Y")
    log.loc[by_delivery, "Date"] = pd.NaT
    log["No. of cargoes"] = log["No. of cargoes"].fillna(1).astype(float)
    names = pd.read_csv(DATA / "supplier_names.csv")
    log = log.merge(names[["supplier_as_logged", "supplier_group", "us_company"]], left_on="Supplier",
                    right_on="supplier_as_logged", how="left").drop(columns="supplier_as_logged")
    log["supplier_group"] = log["supplier_group"].fillna(log["Supplier"])
    lead = int(A("lead_months_approval_to_delivery"))
    dm = [_delivery_month(w, d) for w, d in zip(log["Delivery window"], log["Date"])]
    log["delivery_month"] = [x if pd.notna(x) else (d.to_period("M").to_timestamp() + pd.DateOffset(months=lead) if pd.notna(d) else pd.NaT)
                             for x, d in zip(dm, log["Date"])]
    log["delivery_month_reported"] = [pd.notna(x) for x in dm]
    log["approval_month"] = log["Date"].dt.to_period("M").dt.to_timestamp()
    deliv = pd.read_csv(DATA / "direct_purchase_delivery.csv", parse_dates=["approval_date"])
    ok = deliv[deliv["delivery_status"] == "Confirmed delivered"]
    keys = set(zip(ok["approval_date"], ok["supplier_as_logged"]))
    log["direct_delivered"] = [(d, s) in keys for d, s in zip(log["Date"], log["Supplier"])]
    log["meeting"] = log["Date"].dt.strftime("%Y-%m-%d").fillna("delivery-" + log["delivery_month"].dt.strftime("%Y-%m"))
    return log


def spot_sample(log, include_delivered_direct=True, start="2023-01-01"):
    """Fixed-price spot cargoes (plus confirmed-delivered direct purchases), from `start` (main sample: 2023)."""
    keep = log["Contract type"].eq("Spot")
    if include_delivered_direct:
        keep |= log["Contract type"].eq("Direct procurement") & log["direct_delivered"]
    d = log[keep & log["Price (US$/MMBtu)"].notna()].copy()
    when = d["Date"].fillna(d["delivery_month"])
    return d[when >= start]
