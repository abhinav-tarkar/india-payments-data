"""Adds a new month to card_monthly.csv or upi_monthly.csv, then re-validates.

Examples:
  python scripts/add_month.py card 2026-11 127.5 2.15 "RBI via <outlet>" https://...
  python scripts/add_month.py upi  2026-12 26.10 32.40 "NPCI via <outlet>" https://...

Card values: cards outstanding (millions), spend (Rs lakh crore).
UPI values:  volume (billions), value (Rs lakh crore).
Always prefer the official RBI or NPCI release as the source_url."""
import csv, pathlib, subprocess, sys

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"
FILES = {"card": "card_monthly.csv", "upi": "upi_monthly.csv"}

def main(argv):
    if len(argv) != 7 or argv[1] not in FILES:
        print(__doc__); return 2
    kind, month, a, b, source, url = argv[1:]
    path = DATA / FILES[kind]
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    if any(r["month"] == month for r in rows):
        print(f"{month} is already in {path.name}; edit that row instead."); return 1
    cols = list(rows[0].keys())
    rows.append(dict(zip(cols, [month, a, b, source, url])))
    rows.sort(key=lambda r: r["month"])
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"Added {month} to {path.name}")
    return subprocess.call([sys.executable, str(pathlib.Path(__file__).with_name("validate.py"))])

if __name__ == "__main__":
    sys.exit(main(sys.argv))
