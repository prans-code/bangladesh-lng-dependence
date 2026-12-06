"""Monthly AI helpers (Google Gemini, free tier). Run after scripts/update_live.py.

1. Cargo scout: reads Google News headlines (free RSS feed) and asks Gemini to pick out
   Bangladesh government approvals to buy LNG cargoes made after the latest approval in the
   Cargo Price Log, and lists them with links to the articles
   in data/live/cargo_scout.md. It never edits the Cargo Price Log: a person checks each
   item and adds it by hand. The monthly GitHub job posts the list as a GitHub issue.
2. Change note: two or three plain sentences on what changed since last month in the
   'Latest prices' panel. Every number in the note must be one of the computed figures,
   otherwise a fixed template is used instead.

The key is read from the GEMINI_API_KEY environment variable (a Windows user environment
variable on this PC, a repository secret on GitHub). Without it, the script does nothing.
Run:  python scripts/ai_monthly.py
"""
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "data" / "live"
MODEL = os.environ.get("GEMINI_MODEL", "gemini-flash-lite-latest")   # fast and free; override with GEMINI_MODEL
API = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


def gemini(prompt, search=False):
    body = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.1}}
    if search:
        body["tools"] = [{"google_search": {}}]
    req = urllib.request.Request(API.format(MODEL), data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
    for attempt in (1, 2):
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300))
            break
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 2:
                raise
            time.sleep(65)
    cand = r["candidates"][0]
    text = "".join(p.get("text", "") for p in cand["content"]["parts"])
    chunks = cand.get("groundingMetadata", {}).get("groundingChunks", [])
    return text, [c["web"] for c in chunks if "web" in c]


# ------------------------------------------------------------------ 1. cargo scout
NEWS_QUERIES = ["Bangladesh LNG cargo purchase committee", "Bangladesh govt approves LNG cargoes",
                "Bangladesh LNG spot cargo price MMBtu"]


def news(after):
    """Google News RSS search (free, no key): headlines published after the given date."""
    seen, items = set(), []
    for q in NEWS_QUERIES:
        url = ("https://news.google.com/rss/search?q=" + urllib.parse.quote(f"{q} after:{after:%Y-%m-%d}")
               + "&hl=en-BD&gl=BD&ceid=BD:en")
        try:
            xml = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except Exception as e:
            print("News search failed:", e)
            continue
        for it in ET.fromstring(xml).iter("item"):
            title = (it.findtext("title") or "").strip()
            if title in seen or "lng" not in title.lower() or "cargo" not in title.lower():
                continue
            seen.add(title)
            when = pd.Timestamp(it.findtext("pubDate"))
            if when.date() <= after:
                continue
            items.append({"title": title, "date": when.strftime("%Y-%m-%d"),
                          "source": it.findtext("source") or "", "link": it.findtext("link") or ""})
    return items


def cell(v):
    """News text made safe for one cell of the issue's table: one line, no table or link syntax, no @mentions."""
    s = re.sub(r"\s+", " ", str(v if v is not None else "")).strip()
    for ch in "\\|[]<>`*_":
        s = s.replace(ch, "\\" + ch)
    return s.replace("@", "＠")[:120]


def safe_link(url):
    """Only plain https links, with characters that could break the markdown link encoded."""
    url = (url or "").strip()
    if not url.startswith("https://"):
        return ""
    return urllib.parse.quote(url, safe=":/?&=%#+.,;~-_!*'")


def cargo_scout():
    log = pd.read_excel(ROOT / "data" / "LNG_Cargo_Price_Log.xlsx", sheet_name="Cargo Log")
    last = pd.to_datetime(log.loc[log["Date type"].ne("Delivery"), "Date"], errors="coerce").max().date()
    heads = news(last)
    rows, used_ai = [], False
    if heads:
        listing = "\n".join(f"[{i}] {h['date']} | {h['source']} | {h['title']}" for i, h in enumerate(heads))
        prompt = f"""Below are news headlines (number, date, publisher, headline). Pick ONLY those reporting a
Bangladesh government decision to buy LNG cargoes (purchase committee approvals or similar) made after
{last:%d %B %Y}. Ignore terminals, long-term plans for future years, and other countries.
Group headlines about the same decision. Return ONLY a JSON array, one object per decision:
{{"approval_date": "YYYY-MM-DD (earliest headline date for it)", "cargoes": number or null,
  "supplier": "name or null", "price_usd_mmbtu": number or null, "articles": [headline numbers]}}
Take every value only from the headline text; use null when a headline does not state it. Return [] if none.

{listing}"""
        try:
            text, _ = gemini(prompt)
            m = re.search(r"\[.*\]", text, re.S)
            for d in (json.loads(m.group(0)) if m else []):
                arts = [heads[i] for i in d.get("articles", []) if isinstance(i, int) and 0 <= i < len(heads)]
                if arts:
                    rows.append({**d, "arts": arts})
            used_ai = True
        except Exception as e:          # AI step failed: list the raw headlines instead, so nothing is lost
            print("Cargo scout: AI step failed, raw headlines listed:", e)
            rows = [{"approval_date": h["date"], "cargoes": None, "supplier": None, "price_usd_mmbtu": None,
                     "arts": [h]} for h in heads]
    rows.sort(key=lambda r: r.get("approval_date") or "")
    lines = [f"# Cargo scout, {date.today().day} {date.today():%B %Y}", "",
             f"Possible LNG purchase approvals after the latest one in the Cargo Price Log ({last.day} {last:%B %Y}),",
             ("picked out of Google News headlines by an AI model (Google Gemini)." if used_ai else
              "from Google News headlines (the AI step was unavailable this month, so every matching headline is listed).")
             + " **Nothing has been added to the log.**",
             "Values come from headlines only, so prices are usually missing: open each article, check it, and add",
             "the cargo to the log by hand with its source, as the log's rules require.", ""]
    if rows:
        lines += ["| Approval (first report) | Cargoes | Supplier | US$/MMBtu | Articles |", "|---|---|---|---|---|"]
        for r in rows:
            links = "<br>".join(
                (f"[{cell(a['source'])}: {cell(a['title'][:80])}]({safe_link(a['link'])})" if safe_link(a["link"])
                 else f"{cell(a['source'])}: {cell(a['title'][:80])}") for a in r["arts"][:4])
            lines.append(f"| {cell(r.get('approval_date'))} | {cell(r.get('cargoes') or '')} | "
                         f"{cell(r.get('supplier') or '')} | "
                         f"{cell(r.get('price_usd_mmbtu') or 'not in headline')} | {links} |")
    else:
        lines.append("No new approvals were found in this month's headlines.")
    (LIVE / "cargo_scout.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(rows)


# ------------------------------------------------------------------ 2. change note
def numbers(s):
    return {float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", s)}


def change_note():
    cur = json.loads((LIVE / "latest.json").read_text(encoding="utf-8"))
    try:
        prev = json.loads(subprocess.run(["git", "show", "HEAD:data/live/latest.json"], cwd=ROOT,
                                         capture_output=True, text=True, check=True).stdout)
    except Exception:
        prev = None
    if prev and prev.get("data_month") == cur["data_month"]:
        prev = prev.get("previous")          # re-run in the same month: compare with the month before
    keys = {"brent": "Brent oil, US$ a barrel", "ttf": "European gas price (TTF), US$ per MMBtu",
            "spot_price": "expected spot LNG price, US$ per MMBtu", "contract_price": "contract LNG price, US$ per MMBtu",
            "bill_usd_m": "a year's LNG bill at these prices, US$ million", "loss_tk_crore": "loss on gas a year, Tk crore"}
    facts = {v: cur[k] for k, v in keys.items()}
    if prev:
        facts.update({f"{v} last month": prev[k] for k, v in keys.items()})
        facts.update({f"change in {v}": round(cur[k] - prev[k], 2) for k, v in keys.items()})
    template = (f"In {pd.Timestamp(cur['data_month'] + '-01'):%B %Y} Brent averaged US${cur['brent']:.2f} a barrel and "
                f"European gas US${cur['ttf']:.2f} per MMBtu, which puts a year of LNG at about "
                f"US${cur['bill_usd_m']:,} million on the report's formulas.")
    note, by = template, "template"
    try:
        text, _ = gemini(f"""Write two or three short sentences in plain UK English for a non-specialist reader about what changed
in Bangladesh's LNG costs this month, using ONLY these figures (do not calculate new numbers, do not round
differently, do not speculate about causes, no advice):
{json.dumps(facts, indent=1)}
Data month: {cur['data_month']}. Write money as US$ or Tk as in the labels, with commas in thousands (e.g. US$6,064 million).""")
        text = " ".join(text.split())
        allowed = numbers(json.dumps(facts)) | {abs(v) for v in numbers(json.dumps(facts))} | numbers(cur["data_month"])
        allowed |= {float(y) for y in range(2018, 2032)}
        if text and numbers(text) <= allowed and len(text) < 700:
            note, by = text, f"Google Gemini ({MODEL}), every number checked against the figures"
    except Exception as e:
        print("Change note: AI call failed, template used:", e)
    cur["note"], cur["note_by"] = note, by
    cur["previous"] = {k: prev[k] for k in keys} | {"data_month": prev["data_month"]} if prev else None
    (LIVE / "latest.json").write_text(json.dumps(cur, indent=2), encoding="utf-8")
    js = ("/* Written by scripts/update_live.py and scripts/ai_monthly.py. Not part of the report. */\n"
          f"window.LIVE={json.dumps(cur, separators=(',', ':'))};\n")
    (ROOT / "dashboards" / "live.js").write_text(js, encoding="utf-8")
    return note, by


if __name__ == "__main__":
    if not os.environ.get("GEMINI_API_KEY"):
        print("GEMINI_API_KEY is not set: AI steps skipped.")
        sys.exit(0)
    note, by = change_note()
    print(f"Change note ({by}): {note}")
    n = cargo_scout()
    print(f"Cargo scout: {n} possible new approval(s); see data/live/cargo_scout.md")
    gh_out = os.environ.get("GITHUB_OUTPUT")
    if gh_out:
        with open(gh_out, "a") as f:
            f.write(f"scout_found={n}\n")
