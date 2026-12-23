"""Verify that every visual state has a passing receipt for every required check."""
import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ("axe", "keyboard", "reduced-motion")
HEADERS = ["state", "check", "status"]


def audit(inventory_file, checks_file):
    inventory = inventory_file.read_text(encoding="utf-8-sig").splitlines()
    if not inventory or any(not state or state != state.strip() for state in inventory):
        raise ValueError("inventory must contain one nonempty state ID per line")
    if len(set(inventory)) != len(inventory):
        raise ValueError("inventory contains duplicate state IDs")
    receipts = {}
    expected = {(state, check) for state in inventory for check in REQUIRED}
    with checks_file.open(encoding="utf-8-sig", newline="") as source:
        rows = csv.reader(source, strict=True)
        if next(rows, None) != HEADERS:
            raise ValueError("expected receipt header: state,check,status")
        for number, row in enumerate(rows, start=2):
            if len(row) != 3:
                raise ValueError(f"row {number}: expected state,check,status")
            state, check, status = row
            key = (state, check)
            if key not in expected or key in receipts or status not in {"pass", "fail", "skipped"}:
                raise ValueError(f"row {number}: unknown or duplicate receipt, or invalid status")
            receipts[key] = status
    return [
        f"{state}: {check} {receipts.get((state, check), 'missing')}"
        for state in inventory for check in REQUIRED if receipts.get((state, check)) != "pass"
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("receipts", type=Path)
    args = parser.parse_args()
    try:
        problems = audit(args.inventory, args.receipts)
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"shot-check-receipts: {exc}\n")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    print("PASS: axe, keyboard and reduced motion reported for every visual state")
    return 0


if __name__ == "__main__":
    sys.exit(main())
