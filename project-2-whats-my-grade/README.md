# Task 2: What's My Grade, Really

**Problem:** Encode your teacher's exact grading rules (weights, dropped lowest scores) and compute your real current grade + required final exam score.

**How to use with YOUR real data:**
1. Edit `sample_grades.json` -> replace with your real categories, weights, drop rules, scores, and max points per category.
2. Run: `python3 grade_calc.py your_grades.json`
3. Verify: hand-calculate ONE category average yourself (e.g. Quizzes after dropping lowest) and confirm it matches the script's printed percentage for that category.

**Note:** "renormalized" current grade only weights completed categories (excludes Final if not yet taken), so it reflects your real standing today.
