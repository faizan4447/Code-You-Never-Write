import csv
import sys
import re
import os
from collections import defaultdict

def clean_amount(val):
    # Remove currency symbols, spaces, commas, and handle negative signs
    cleaned = re.sub(r'[^\d.-]', '', val)
    return float(cleaned) if cleaned else 0.0

def load(path):
    rows = []
    # Using utf-8-sig automatically handles Byte Order Mark (BOM)
    with open(path, encoding='utf-8-sig') as f:
        # Standardize headers by stripping whitespace and converting to lowercase
        reader = csv.DictReader(f)
        if reader.fieldnames:
            reader.fieldnames = [field.strip().lower() for field in reader.fieldnames]
        
        for r in reader:
            # Skip empty rows or rows missing keys
            if not r or 'amount' not in r or 'date' not in r or 'description' not in r:
                continue
            try:
                r['amount'] = clean_amount(r['amount'])
                # Strip whitespaces from values
                r['date'] = r['date'].strip()
                r['description'] = r['description'].strip()
                rows.append(r)
            except ValueError:
                # Handle value errors gracefully
                continue
    return rows

def find_recurring(rows):
    by_desc = defaultdict(set)
    for r in rows:
        if len(r['date']) >= 7:
            month = r['date'][:7] # YYYY-MM
            by_desc[r['description']].add(month)
    return {d: sorted(m) for d, m in by_desc.items() if len(m) >= 2}

def find_duplicates(rows):
    seen = defaultdict(list)
    for r in rows:
        key = (r['date'], r['description'], r['amount'])
        seen[key].append(r)
    return {k: v for k, v in seen.items() if len(v) > 1}

def main():
    # Script jis folder mein saved hai uski directory nikalte hain
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Agar command line se pass ki gayi hai koi file:
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        # 2. Agar direct double-click kiya gaya hai:
        path_real = os.path.join(script_dir, "real_transactions.csv")
        path_sample = os.path.join(script_dir, "sample_transactions.csv")
        
        # Pehle check karein agar 'real_transactions.csv' maujood hai
        if os.path.exists(path_real):
            csv_path = path_real
            print("Running on: real_transactions.csv")
        # Warna backup ke taur par 'sample_transactions.csv' uthayein
        elif os.path.exists(path_sample):
            csv_path = path_sample
            print("Running on: sample_transactions.csv")
        else:
            # Agar dono hi nahi mili toh default path path_real par fail hone dein
            csv_path = path_real

    try:
        rows = load(csv_path)
    except FileNotFoundError:
        print(f"\n[Error]: No transaction files found! We searched for:")
        print(f"  1. real_transactions.csv")
        print(f"  2. sample_transactions.csv")
        print(f"Location: {script_dir}")
        input("\nPress Enter to exit...")
        return
    except Exception as e:
        print(f"Error loading file: {e}")
        input("\nPress Enter to exit...")
        return

    if not rows:
        print("No transactions found or incorrect column headers. Expected: 'date', 'description', 'amount'.")
        input("\nPress Enter to exit...")
        return

    total = sum(r['amount'] for r in rows)
    print(f"Total spend in file: {total:.2f}")

    print("\n-- Recurring charges (subscriptions) --")
    recurring = find_recurring(rows)
    if recurring:
        for desc, months in recurring.items():
            print(f"  {desc}: seen in {len(months)} months -> {months}")
    else:
        print("  No recurring charges found.")

    print("\n-- Possible duplicate charges (same day, same desc & amount) --")
    duplicates = find_duplicates(rows)
    if duplicates:
        for key, entries in duplicates.items():
            print(f"  {key[0]} | {key[1]} | {key[2]:.2f}: charged {len(entries)} times")
    else:
        print("  No possible duplicate charges found.")

    # Window ko open rakhne ke liye
    print("\n" + "="*40)
    input("Analysis complete! Press Enter to close this window...")

if __name__ == "__main__":
    main()