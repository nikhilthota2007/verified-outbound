# Hand-labeled accuracy eval (ROADMAP 5)

`labels.csv` holds 60 providers: 12 from each phone-confidence × stale group in the 2026-12-03 NJ run (seed `20261203`).
There's no "High + stale" group because the rules never produce one. These labels are **filled in by hand by the project owner**, and nothing in this folder generates or guesses them.

## How to label one row

1. Call `chosen_phone` (or check the practice's own website or an insurer directory). Record:
   - `label_phone_reaches_practice`: `Y` if it reaches the practice where this provider sees patients, `N` if it doesn't (wrong number, disconnected, different practice), or `U` if you can't tell.
2. If `nppes_phone` differs from `chosen_phone`, check it too and set `label_nppes_phone_reaches_practice` (Y/N/U).
3. If you learned the right number, put it in `label_correct_phone_if_different`.
4. `label_provider_practices_here`: Y/N/U.
5. `label_method`: `call`, `website`, `directory`, or `other`. `label_date`: YYYY-MM-DD. Notes are optional.

Leave a cell blank if you haven't checked it. Blank and `U` rows are excluded from scoring, never counted as right or wrong.

## Score

```bash
.venv/bin/python -m evals.accuracy.score_labels   # writes evals/accuracy/results.md
```

It reports:
- **Calibration:** the rate at which the chosen phone reaches the practice, by confidence level, with Wilson 95% intervals and whether High ≥ Medium ≥ Low holds.
- **A population-weighted overall accuracy**, using stratum sizes from leads.csv.
- **Precision and recall** of two flags for spotting an outdated NPPES phone: `is_stale` and "CMS disagrees."

`make_sample.py` refuses to overwrite a `labels.csv` that already has labels.
