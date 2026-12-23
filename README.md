# Shot Check Receipts

A dependency-free Python gate for screenshot CI where generated and handwritten paths can drift. A successful capture is not evidence that its accessibility checks ran.

1. Write one stable ID per line to `states.txt` from the capture plan, **independent of check results**. Include app, state and any theme/viewport/browser variant required by your own policy.
2. Have each executed check emit one CSV receipt: `state,check,status`. Required checks are `axe`, `keyboard`, and `reduced-motion`. Allowed results: `pass`, `fail`, `skipped`.
3. Compare current-run inventory to current-run receipts:

```sh
python shot_check_receipts.py states.txt receipts.csv
python -m unittest -v
```

Missing, failed and skipped entries all fail the gate (exit 1); invalid inputs exit 2. A green handwritten route does not satisfy a generated route, nor does a desktop entry satisfy its mobile counterpart. Give one receipt per state and check after collecting retries; duplicates are rejected. Use trusted producer output, not guessed or reused receipts.

The test simulates a green capture whose generated filter state has no checks, then exercises full and partial reports. This gate neither discovers routes nor runs axe, keyboard or reduced-motion checks. No upstream integration is included.
