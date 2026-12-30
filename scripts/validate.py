"""Checks every dataset in data/ before it is published.
Run: python scripts/validate.py      (Python 3 standard library only; exits 1 on any problem)"""
import csv, pathlib, re, sys

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"

# file -> {column: (min, max)} for numeric columns, plus the key column
RULES = {
    "card_issuers_monthly.csv": {"key": ["month", "issuer"], "num": {"spend_inr_cr": (100, 500000), "cards_outstanding_mn": (0.1, 100)}},
    "card_monthly.csv": {"key": "month", "num": {"cards_outstanding_mn": (50, 400), "spend_inr_lakh_cr": (0.5, 10)}},
    "upi_monthly.csv": {"key": "month", "num": {"upi_volume_bn": (1, 100), "upi_value_inr_lakh_cr": (1, 100)}},
    "card_issuers_apr2026.csv": {"key": "issuer", "num": {"spend_inr_cr": (100, 500000), "cards_outstanding_mn": (0.1, 100), "spend_yoy_pct": (-100, 500)}},
    "ombudsman_complaints_fy25.csv": {"key": "category", "num": {"share_pct_fy25": (0, 100)}},
}
MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")

def check(name, rule):
    errors, path = [], DATA / name
    key = rule["key"] if isinstance(rule["key"], list) else [rule["key"]]
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    if not rows:
        return [f"{name}: no rows"]
    for col in ["source", "source_url", *key, *rule["num"]]:
        if col not in rows[0]:
            errors.append(f"{name}: missing column '{col}'")
    if errors:
        return errors
    keys = [tuple(r[k] for k in key) for r in rows]
    if len(keys) != len(set(keys)):
        errors.append(f"{name}: duplicate {' + '.join(key)} values")
    for i, r in enumerate(rows, start=2):
        if "month" in key and not MONTH.match(r["month"]):
            errors.append(f"{name} line {i}: month '{r['month']}' is not YYYY-MM")
        if not r["source_url"].startswith("https://"):
            errors.append(f"{name} line {i}: source_url must be an https link")
        for col, (lo, hi) in rule["num"].items():
            try:
                v = float(r[col])
            except ValueError:
                errors.append(f"{name} line {i}: {col} '{r[col]}' is not a number"); continue
            if not lo <= v <= hi:
                errors.append(f"{name} line {i}: {col} {v} outside the expected range {lo}-{hi}")
    if "month" in key and [k[0] for k in keys] != sorted(k[0] for k in keys):
        errors.append(f"{name}: months are not in order")
    if name.startswith("ombudsman"):
        total = sum(float(r["share_pct_fy25"]) for r in rows)
        if abs(total - 100) > 0.05:
            errors.append(f"{name}: shares add up to {total:.2f}, not 100")
    return errors

def cross_check():
    """The April file and the monthly file describe the same banks, so their April numbers must agree."""
    read = lambda name: list(csv.DictReader(open(DATA / name, encoding="utf-8")))
    monthly = {r["issuer"]: r for r in read("card_issuers_monthly.csv") if r["month"] == "2026-04"}
    return [f"card_issuers_apr2026.csv: {r['issuer']} {col} differs from card_issuers_monthly.csv"
            for r in read("card_issuers_apr2026.csv") for col in ("spend_inr_cr", "cards_outstanding_mn")
            if monthly.get(r["issuer"], {}).get(col) != r[col]]


def unlisted():
    """Every file in data/ needs a rule, so a new dataset cannot skip these checks."""
    return [f"{p.name}: no rule in RULES" for p in sorted(DATA.glob("*.csv")) if p.name not in RULES]


if __name__ == "__main__":
    problems = unlisted()
    for name, rule in RULES.items():
        found = check(name, rule)
        problems += found
        print(f"{'FAIL' if found else 'ok  '}  {name}")
    if not problems:
        problems = cross_check()
    for p in problems:
        print("  -", p)
    sys.exit(1 if problems else 0)
