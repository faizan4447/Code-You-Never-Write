# Task 4: Organize the Mess

**Problem:** Find duplicates and large files in a messy folder — safely, without touching originals.

**Safety design:**
- Script never deletes anything. Duplicates are only MOVED (to a `_duplicates_for_review` folder) when you pass `--approve`.
- Default run = dry-run only, prints the plan, changes nothing.
- Large files are only flagged, never moved/deleted.

**How to use with YOUR real folder:**
1. `cp -r your_folder your_folder_COPY` (work only on the copy)
2. `python3 organize.py your_folder_COPY` -> review the printed plan
3. If it looks right: `python3 organize.py your_folder_COPY --approve`
4. Verify: spot-check a few files in `your_folder_COPY_duplicates_for_review` — confirm they really are duplicates before permanently deleting them yourself.
5. Your original `your_folder` is never touched.
