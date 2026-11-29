# 2020–2023 spot cargo batch (6 October 2026)

Three research passes (one per period) built cargo-by-cargo rows from public press reports. Each figure was read on the source page. The CSVs here are the raw research output. What was merged into the master Cargo Log is listed in `data/audit_trail/cargo_log_changes_2026-10-06.csv` (batch "2020-23").

## Independent spot-check

Claude re-opened 8 sampled sources and all 8 matched:

- BSS 6 Oct 2021 (Vitol US$35.8932, Gunvor US$36.9506)
- The Daily Star 11 Mar 2021 (Vitol 7.44, AOT 8.345)
- bdnews24 23 Feb 2022 (Vitol 29.7)
- BSS 18 May 2022 (Vitol, Tk 909.14 crore, no price)
- BSS 1 Jun 2022 (Gunvor, Tk 838.91 crore, no price)
- TBS 28 Feb 2023 (Vitol 16.10)
- BSS 14 Jun 2023 (Excelerate 13.9)
- SANEM 2024 report, RPGCL table

## Counts compared with official figures

| Period | Official | In the log after the merge | Priced |
| --- | --- | --- | --- |
| 2020 | about 1 | 1 (Vitol US$3.8321, approved 2 Sep 2020) | 1 |
| FY2020–21 | 11 spot (RPGCL via SANEM; CPD) | 11, an exact match | 9 |
| 2021 | 16 | 14–15 (1–2 short; probably a fourth Excelerate cargo) | 13 |
| FY2021–22 | 18 spot (RPGCL via SANEM) | — | — |
| 2022 | 12 (FE 31 May 2022; S&P 2 Jun 2022) vs 24 (FE Dec 2023) | 9 (3 existing + 6 added) | 5 |
| 2023 | 23 (S&P; FE) | 23 rows (19 existing + 4 added) | 18 |

**2022 count:** RPGCL's figure of 18 spot cargoes in FY2021–22 (July 2021 to June 2022), with none bought after June 2022, means the FE figure of 24 cannot be right. An exact 2022 number needs a confirmed count for late 2021, which was not found. Both press figures are kept and the conflict is recorded.

## Not added as new cargoes (possible duplicates)

- **22 Sep 2021, Vitol, US$29.89** (Dhaka Tribune, UNB): probably the same cargo as ID 1 (Vitol, September 2021, US$28 per FE). ID 1 is now marked "Conflicting sources".
- **18 May 2022, Vitol, Tk 909.14 crore** (BSS): probably one of IDs 4/5 (Vitol, June 2022 deliveries). It is noted on both rows.

## Conflicts recorded on existing rows (values unchanged)

- **ID 7:** approval date 31 Jan (TBS) vs 1 Feb 2023.
- **ID 8:** approval date 14 vs 15 Feb 2023.
- **ID 12:** price 10.90 (New Age) vs 10.98.
- **ID 14:** price 12.47 vs 12.49.
- **ID 22:** taka total 674.35 vs 647.35 crore; delivery 12–13 Oct vs 25–26 Oct 2023.

## Gaps (left blank, not estimated)

- **Missing prices:**
  - 16 Jun 2021 Excelerate (source: "unit price … not disclosed")
  - IDs 18, 19, 20, 24 and 25 (2023)
  - the Feb 2022 Total cargo
  - the April and May 2022 cargoes, except one at US$35, itself a conflict
- **Missing suppliers:** the April and May 2022 cargoes.
- **US$38.93:** quoted as the 2022 maximum, but not found in any 2022 source; the highest found is about US$36.

## Sources that could not be read

These were not reached by any other route:

- Hellenic Shipping News (HTTP 429)
- New Age article pages (HTTP 403)
- Samakal (HTTP 403)
- ep-bd.com (connection timeout)
- Natural Gas World (paywalled; only the open summary was read)

The search allowance ran out before the remaining 2021–2023 gaps could be traced. Next targets: UNB, BSS and TBS approval reports for May–Sep 2021, Feb–Apr 2022 and Jul–Oct 2023.
