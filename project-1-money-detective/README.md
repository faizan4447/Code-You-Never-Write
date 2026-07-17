# Task 1: Money Detective

**Problem:** Find recurring charges, forgotten subscriptions, duplicate payments in your own transaction history.

**How to use with YOUR real data:**
1. Export your bank/wallet history as CSV with columns: date,description,amount
2. Run: `python3 money_detective.py your_real_transactions.csv`
3. Verify: compare the printed "Total spend" against a total you already know (e.g. your bank statement summary). Only trust the recurring/duplicate list if this matches.

**Do not commit your real CSV to git** — only the sample_transactions.csv (dummy data) stays in the repo.
