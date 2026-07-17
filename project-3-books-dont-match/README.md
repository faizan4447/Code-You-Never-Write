# Task 3: The Books Don't Match

**Problem:** Reconcile a hand-counted known total against a messy digital payment record with inconsistent memos.

**How to use with YOUR real data:**
1. Put your real hand-counted total in `name_rules.json` -> `expected_total`.
2. Add your real name-matching rules to `aliases` (raw memo text -> real person name).
3. Put the raw payment export (unedited) into a CSV: date,memo,amount.
4. Run: `python3 reconcile.py your_payments.csv name_rules.json`
5. Verify: the "Digital records total" should equal the sum you'd get by adding the CSV amounts yourself. The important check is the **gap** vs your known expected_total, plus the unmatched list you follow up on manually.
