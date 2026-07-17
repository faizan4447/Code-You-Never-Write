import os
import sys
import shutil
import hashlib
from collections import defaultdict

LARGE_FILE_MB = 2

def hash_file(path):
    h = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                h.update(chunk)
        return h.hexdigest()
    except Exception as e:
        return None

def scan(folder):
    by_hash = defaultdict(list)
    large_files = []
    
    # Safely search folder
    for root, _, files in os.walk(folder):
        for name in files:
            path = os.path.join(root, name)
            try:
                size_mb = os.path.getsize(path) / (1024 * 1024)
                f_hash = hash_file(path)
                if f_hash:
                    by_hash[f_hash].append(path)
                if size_mb >= LARGE_FILE_MB:
                    large_files.append((path, size_mb))
            except Exception:
                continue
                
    duplicates = {h: paths for h, paths in by_hash.items() if len(paths) > 1}
    return duplicates, large_files

def build_plan(folder):
    duplicates, large_files = scan(folder)
    plan = []
    for h, paths in duplicates.items():
        keep = paths[0]
        for dup in paths[1:]:
            plan.append({"action": "delete_duplicate", "file": dup, "keep": keep})
    for path, size_mb in large_files:
        plan.append({"action": "flag_large", "file": path, "size_mb": round(size_mb, 2)})
    return plan

def print_plan(plan):
    print("\n" + "="*20 + " DRY RUN: Proposed Operations " + "="*20)
    if not plan:
        print("  No duplicates or large files found! Your folder is already clean.")
        return
        
    for i, op in enumerate(plan, 1):
        if op["action"] == "delete_duplicate":
            print(f"  {i:2}. [MOVE] duplicate to review folder: {os.path.basename(op['file'])}")
            print(f"       Original to keep: {op['keep']}\n")
        elif op["action"] == "flag_large":
            print(f"  {i:2}. [FLAG] Large file ({op['size_mb']} MB): {op['file']}\n")

def execute(plan, review_folder):
    os.makedirs(review_folder, exist_ok=True)
    moved_count = 0
    print("\n" + "="*20 + " Executing Safe Clean-up " + "="*20)
    for op in plan:
        if op["action"] == "delete_duplicate":
            # Never delete: move duplicate into a "for_review" folder instead
            dest = os.path.join(review_folder, os.path.basename(op["file"]))
            # If a file with same name exists in review folder, make name unique
            base, ext = os.path.splitext(os.path.basename(op["file"]))
            counter = 1
            while os.path.exists(dest):
                dest = os.path.join(review_folder, f"{base}_{counter}{ext}")
                counter += 1
                
            try:
                shutil.move(op["file"], dest)
                print(f"  [MOVED] Duplicate -> {dest}")
                moved_count += 1
            except Exception as e:
                print(f"  [ERROR] Could not move {op['file']}: {e}")
        elif op["action"] == "flag_large":
            print(f"  [KEEP] Large file kept in place (flagged only): {op['file']}")
    
    print(f"\nSuccessfully moved {moved_count} duplicate file(s) to: {review_folder}")

def create_demo_folder(folder_name):
    # Dummy folder automation if it doesn't exist
    if not os.path.exists(folder_name):
        print(f"Demo folder '{folder_name}' not found. Creating it with dummy files for testing...")
        os.makedirs(folder_name, exist_ok=True)
        
        # Create normal files
        with open(os.path.join(folder_name, "document.txt"), "w") as f:
            f.write("This is a unique school essay or text document.")
            
        # Create identical files (duplicates)
        with open(os.path.join(folder_name, "photo_backup.png"), "w") as f:
            f.write("Simulated binary data of a photo.")
        with open(os.path.join(folder_name, "photo_copy.png"), "w") as f:
            f.write("Simulated binary data of a photo.") # Same exact content
            
        # Create a large file (> 2MB)
        with open(os.path.join(folder_name, "heavy_video.mp4"), "wb") as f:
            f.write(b"\0" * (2 * 1024 * 1024 + 500)) # Just over 2MB

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Set targeted folder
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        folder = sys.argv[1]
    else:
        folder = os.path.join(script_dir, "demo_messy_folder")
        # Automate creation of test messy folder if not present
        create_demo_folder(folder)

    print(f"Scanning target folder: {folder}")
    print("="*60)
    
    plan = build_plan(folder)
    print_plan(plan)
    
    print("="*60)
    print(f"\n{len(plan)} operation(s) proposed.")
    print("No changes have been made yet.")
    
    # Safe Interactive Execution Prompt
    if len(plan) > 0:
        choice = input("\nDo you want to approve and execute duplicate moves? (y/n): ").strip().lower()
        if choice == 'y':
            review_folder = folder.rstrip("/\\") + "_duplicates_for_review"
            execute(plan, review_folder)
        else:
            print("\nSafe Mode: No operations executed.")
    
    print("\n" + "="*60)
    input("Process complete! Press Enter to close this window...")

if __name__ == "__main__":
    main()