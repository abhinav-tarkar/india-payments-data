# India Payments Data

[![Validate](https://github.com/abhinav-tarkar/india-payments-data/actions/workflows/validate.yml/badge.svg)](https://github.com/abhinav-tarkar/india-payments-data/actions/workflows/validate.yml) ![Format: CSV](https://img.shields.io/badge/format-CSV-orange?style=flat-square) [![License: MIT](https://img.shields.io/badge/code-MIT-blue?style=flat-square)](LICENSE)

Clean, source-linked CSVs of India's credit card and UPI statistics, ready for analysis in Excel, Python, R or SQL. Every row links to where its numbers came from, and a validator checks the data on every change.

[Portfolio](https://abhinav-tarkar.github.io/) · Used in: [Card Pulse](https://github.com/abhinav-tarkar/card-pulse) · [UPI × Credit](https://github.com/abhinav-tarkar/upi-credit) · [Complaint Radar](https://github.com/abhinav-tarkar/complaint-radar) · [SQL Workbench](https://github.com/abhinav-tarkar/sql-workbench)


**[Browse the data](https://abhinav-tarkar.github.io/data/):** search every row, see who reported it, and run the rules in your browser. The page reads this repository live. Its source is `page/`; the website holds an identical copy, so change it here first. The rules are in [`rules.json`](rules.json), used by both the page and `scripts/validate.py`.

## Datasets

| File | Period | Columns |
| --- | --- | --- |
| [`data/card_monthly.csv`](data/card_monthly.csv) | Jan–Oct 2026, monthly | `month`, `cards_outstanding_mn`, `spend_inr_lakh_cr`, `source`, `source_url` |
| [`data/upi_monthly.csv`](data/upi_monthly.csv) | Jan–Nov 2026, monthly | `month`, `upi_volume_bn`, `upi_value_inr_lakh_cr`, `source`, `source_url` |
| [`data/card_issuers_apr2026.csv`](data/card_issuers_apr2026.csv) | April 2026 | `issuer`, `spend_inr_cr`, `cards_outstanding_mn`, `spend_yoy_pct`, `source`, `source_url` |
| [`data/card_issuers_monthly.csv`](data/card_issuers_monthly.csv) | Jan, Apr and Oct 2026 | `month`, `issuer`, `spend_inr_cr`, `cards_outstanding_mn`, `source`, `source_url` |
| [`data/ombudsman_complaints_fy25.csv`](data/ombudsman_complaints_fy25.csv) | FY 2024-25 | `category`, `share_pct_fy25`, `source`, `source_url` |

**Units.** `_mn` = millions, `_bn` = billions, `lakh_cr` = ₹ lakh crore (₹10¹²), `_cr` = ₹ crore (₹10⁷). Months are `YYYY-MM`.

## Load it

**No code:** click a file in the table above, then **Download raw file** (or press **Raw** and save the page). The files open in Excel and Google Sheets.

**Excel:** *Data → From Text/CSV*, then paste a raw file's link, for example `https://raw.githubusercontent.com/abhinav-tarkar/india-payments-data/main/data/upi_monthly.csv`.

**Python (pandas):**

```python
import pandas as pd
cards = pd.read_csv("https://raw.githubusercontent.com/abhinav-tarkar/india-payments-data/main/data/card_monthly.csv")
cards["spend_per_card_inr"] = cards.spend_inr_lakh_cr * 1e12 / (cards.cards_outstanding_mn * 1e6)
```

## Sources and accuracy

The figures were compiled from press reports of official RBI and NPCI releases, and each row links to the report used. Press reports round numbers and occasionally differ; for anything important, check the official releases:

- RBI Bank-wise ATM/POS/Card Statistics: <https://rbi.org.in/Scripts/ATMView.aspx>
- NPCI monthly metrics: <https://www.npci.org.in/product/upi/product-statistics>
- RBI Annual Report of the Ombudsman Scheme 2024-25: <https://rbi.org.in/Scripts/PublicationsView.aspx?id=23441>

## Add a month

The scripts need only [Python 3](https://www.python.org/downloads/) (standard library).

```bash
python scripts/add_month.py upi 2026-12 <volume_bn> <value_lakh_cr> "NPCI" <source_url>
python scripts/validate.py
```

The validator checks columns, month format and order, duplicates, value ranges, https source links, that complaint shares add to 100, and that the two issuer files agree. It runs automatically on every change.

## One source, four copies

Card Pulse, Complaint Radar, UPI × Credit and SQL Workbench each need the files next to their code, so they hold copies. **This repository is the only place to change a number.** [`downstream.json`](downstream.json) lists which file goes where.

- Every Monday each project compares its copies with this repository. If they differ, it opens a pull request with the new rows.
- Editing a copy by hand fails that project's check.
- On Tuesdays a check here fails if a project is still behind.

```bash
python scripts/sync.py upi-credit ../upi-credit            # update a project you have cloned
python scripts/sync.py upi-credit ../upi-credit --check    # only compare
```

GitHub pauses scheduled runs in a public repository after 60 days without activity. Any commit, or **Run workflow** in the Actions tab, starts them again.

## Contributing

Corrections are welcome. Open an issue or pull request with the corrected value and a link to the official release. Rows sourced directly from RBI or NPCI files are especially welcome.

## Licence

Code (`scripts/`) is MIT-licensed. The compiled data is free to reuse with attribution: *"India Payments Data, Abhinav Kumar Tarkar, compiled from RBI and NPCI releases."*

---

Part of [Abhinav Kumar Tarkar's product portfolio](https://abhinav-tarkar.github.io/). Figures are compiled from public RBI and NPCI releases as reported in the press; every row links to its source. Product proposals are my own and do not reflect any employer's plans.
