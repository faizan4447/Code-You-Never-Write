import json
import sys
import os

def category_percent(cat, maxs):
    scores = sorted(cat["scores"])
    drop = cat.get("drop_lowest", 0)
    kept = scores[drop:] if drop else scores
    if not kept:
        return None  # No scores yet (e.g., Final not taken yet)
    avg = sum(kept) / len(kept)
    return avg / maxs * 100

def main():
    # Jis folder mein script chal rahi hai uski directory nikalte hain
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 1. Agar terminal se koi file pass ki gayi ho:
    if len(sys.argv) > 1:
        json_path = sys.argv[1]
    else:
        # 2. Agar direct run kiya gaya ho toh auto-detect karein:
        path_real = os.path.join(script_dir, "real_grades.json")
        path_sample = os.path.join(script_dir, "sample_grades.json")
        
        if os.path.exists(path_real):
            json_path = path_real
            print("Running on: real_grades.json")
        elif os.path.exists(path_sample):
            json_path = path_sample
            print("Running on: sample_grades.json")
        else:
            # Agar dono nahi hain toh default set karein taake error block run ho
            json_path = path_real

    try:
        with open(json_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"\n[Error]: No grading files found! We searched for:")
        print(f"  1. real_grades.json")
        print(f"  2. sample_grades.json")
        print(f"Location: {script_dir}")
        print("\n" + "="*45)
        input("Press Enter to exit...")
        return
    except json.JSONDecodeError:
        print(f"\n[Error]: Your JSON file is not properly formatted! Please check the commas and brackets.")
        input("Press Enter to exit...")
        return
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")
        return

    cats = data["categories"]
    maxs = data["max_score"]

    weighted_sum = 0.0
    weight_with_scores = 0.0
    weight_missing = 0.0
    
    print("\n" + "="*20 + " Category Breakdown " + "="*20)
    for name, cat in cats.items():
        pct = category_percent(cat, maxs[name])
        w = cat["weight"]
        if pct is None:
            print(f"  {name:15}: No scores yet (weight {w*100:.0f}%)")
            weight_missing += w
            continue
        print(f"  {name:15}: {pct:6.2f}%  (weight {w*100:.0f}%)")
        weighted_sum += pct * w
        weight_with_scores += w

    print("="*60)
    current_grade = weighted_sum / weight_with_scores if weight_with_scores else 0
    print(f"\nCurrent grade (weighted among completed categories): {current_grade:.2f}%")

    target = data.get("target_grade_percent")
    if target and weight_missing > 0:
        # Solve: target = weighted_sum + needed_pct * weight_missing (over full 100% weight)
        needed = (target - weighted_sum) / weight_missing
        print(f"To reach {target}% overall target, you need: {needed:.2f}% in the remaining category/categories.")
    elif target:
        print(f"\nAll exams are completed! Your target was {target}%, and you got {weighted_sum:.2f}%")

    print("\n" + "="*60)
    input("Analysis complete! Press Enter to close this window...")

if __name__ == "__main__":
    main()