import csv
import json
import sys
import os
from collections import defaultdict

def main():
    # Script directory track karna
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # --- 1. Files Configuration & Auto-Detect ---
    if len(sys.argv) > 2:
        csv_path = sys.argv[1]
        rules_path = sys.argv[2]
    else:
        # Auto-detect JSON file
        path_real_json = os.path.join(script_dir, "real_rules.json")
        path_sample_json = os.path.join(script_dir, "name_rules.json")
        rules_path = path_real_json if os.path.exists(path_real_json) else path_sample_json

        # Auto-detect CSV file
        path_real_csv = os.path.join(script_dir, "real_payments.csv")
        path_sample_csv = os.path.join(script_dir, "sample_payments.csv")
        csv_path = path_real_csv if os.path.exists(path_real_csv) else path_sample_csv

    # --- 2. Load JSON Rules ---
    try:
        with open(rules_path, 'r', encoding='utf-8') as f:
            rules = json.load(f)
    except FileNotFoundError:
        print(f"\n[Error]: JSON Rules file not found at: {rules_path}")
        print("Please ensure 'name_rules.json' or 'real_rules.json' exists in the folder.")
        print("\n" + "="*45)
        input("Press Enter to exit...")
        return
    except json.JSONDecodeError:
        print(f"\n[Error]: JSON format is invalid! Please check commas and brackets in your JSON file.")
        input("Press Enter to exit...")
        return

    aliases = rules.get("aliases", {})
    expected_total = rules.get("expected_total", 0.0)

    # Standardize alias keys to lowercase for robust matching
    clean_aliases = {k.strip().lower(): v for k, v in aliases.items()}

    # --- 3. Load & Reconcile CSV ---
    by_person = defaultdict(float)
    unmatched = []

    try:
        with open(csv_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            # Headers lowercase and stripped
            if reader.fieldnames:
                reader.fieldnames = [field.strip().lower() for field in reader.fieldnames]

            for r in reader:
                # Check required columns
                if not r or 'memo' not in r or 'amount' not in r:
                    continue
                
                memo = r["memo"].strip()
                try:
                    amt = float(r["amount"])
                except ValueError:
                    continue # skip header repeats or non-numeric amounts

                # Match using case-insensitive lookup
                person = clean_aliases.get(memo.lower())
                if person:
                    by_person[person] += amt
                else:
                    unmatched.append({
                        "date": r.get("date", "N/A").strip(),
                        "memo": memo,
                        "amount": amt
                    })
    except FileNotFoundError:
        print(f"\n[Error]: CSV payments file not found at: {csv_path}")
        print("Please ensure 'sample_payments.csv' or 'real_payments.csv' exists in the folder.")
        print("\n" + "="*45)
        input("Press Enter to exit...")
        return

    # --- 4. Print Results ---
    # Display which files were used
    print(f"Running on: {os.path.basename(csv_path)} & {os.path.basename(rules_path)}")
    print("="*60)
    
    collected_total = sum(by_person.values()) + sum(r["amount"] for r in unmatched)

    print(f"Expected total (your hand-count): {expected_total:.2f}")
    print(f"Digital records total:            {collected_total:.2f}")
    gap = expected_total - collected_total
    print(f"Gap:                              {gap:.2f}")
    print("="*60)

    print("\n-- By person (matched via your naming rules) --")
    if by_person:
        for person, amt in sorted(by_person.items()):
            print(f"  {person:20}: {amt:.2f}")
    else:
        print("  No matched persons found.")

    print("\n-- Unmatched entries (need follow-up / new rule) --")
    if unmatched:
        for r in unmatched:
            print(f"  {r['date']:10} | {r['memo']:25} | {r['amount']:.2f}")
    else:
        print("  None! All entries matched perfectly.")

    print("\n" + "="*60)
    input("Analysis complete! Press Enter to close this window...")

if __name__ == "__main__":
    main()