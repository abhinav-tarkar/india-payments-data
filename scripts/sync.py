"""Keeps the copies of this data in other repositories identical to data/.

The four projects below need the CSV files next to their pages, so they hold copies. Those copies are generated:
change the numbers here, never there. downstream.json says which file goes where.

  python scripts/sync.py card-pulse ../card-pulse           # write the copies
  python scripts/sync.py card-pulse ../card-pulse --check   # change nothing; exit 1 if a copy differs
  python scripts/sync.py --all ..                           # every project, cloned side by side in one folder

Python 3 standard library only."""
import argparse, calendar, csv, io, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAP = json.loads((ROOT / "downstream.json").read_text(encoding="utf-8"))


def month_end(month):
    year, m = map(int, month.split("-"))
    return f"{month}-{calendar.monthrange(year, m)[1]:02d}"


def render(entry):
    """The exact text a copy should hold. as_of, where asked for, is the last day of the period a row describes."""
    with open(ROOT / "data" / entry["source"], encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        columns, rows = list(reader.fieldnames), list(reader)
    rule = entry.get("as_of")
    if rule:
        columns.append("as_of")
        for r in rows:
            r["as_of"] = month_end(r["month"]) if rule == "month_end" else rule
    out = io.StringIO()
    w = csv.DictWriter(out, columns, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def difference(name, have, want):
    """Readable lines for one file: which rows are missing, extra or changed."""
    if have is None:
        return [f"{name}: missing"]
    old, new = have.splitlines(), want.splitlines()
    lines = [f"- {x}" for x in old if x not in new] + [f"+ {x}" for x in new if x not in old]
    return [f"{name}: differs from india-payments-data", *("    " + x[:160] for x in lines or ["row order or line endings differ"])]


def sync(project, folder, check):
    drift = []
    for entry in MAP[project]:
        path, want = folder / entry["target"], render(entry)
        have = path.read_bytes().decode("utf-8") if path.exists() else None
        if have == want:
            continue
        drift += difference(f"{project}/{entry['target']}", have, want)
        if not check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(want.encode("utf-8"))
    print("\n".join(drift) if drift else f"{project}: {len(MAP[project])} file(s) match")
    if drift and not check:
        print(f"{project}: updated")
    return bool(drift)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("project", nargs="?", choices=sorted(MAP))
    a.add_argument("folder", type=pathlib.Path)
    a.add_argument("--all", action="store_true", help="folder holds every project, each in a folder of its own name")
    a.add_argument("--check", action="store_true")
    args = a.parse_args()
    if bool(args.project) == args.all:
        a.error("give one project, or --all")
    todo = {p: args.folder / p for p in MAP} if args.all else {args.project: args.folder}
    for folder in todo.values():
        if not folder.is_dir():
            a.error(f"{folder} is not a folder")
    drift = [sync(p, f, args.check) for p, f in todo.items()]
    return int(args.check and any(drift))


if __name__ == "__main__":
    sys.exit(main())
