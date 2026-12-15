# COMP7409A Assignment 1 — Independent Review

**Reviewed:** `Assignment1/completed/Fraud-Detection.ipynb` and `submission/Assignment1/test_predictions.csv` (sha256-identical to the completed copy). The original template and tags were read from `Assignment1/original/COMP7409A-Assignment1/Fraud-Detection.ipynb`.

**Environment:** `.venv-a1/Scripts/python.exe` (Python 3.12.13, sklearn 1.6.1, imblearn 0.13.0, pandas 2.3.3, numpy 2.0.2, scipy 1.18.1). All work was read-only outside `review/a1_scratch/`; source hashes were unchanged after the review.

**Bottom line**

- **Code behaviour (Sections 1–9, 80 points): 80/80 expected.** All 24 code cells execute top-to-bottom in a fresh kernel, all required functions/signatures/tags are preserved, and the regenerated CSV is byte-identical to the submitted CSV.
- **Only code-point risk:** a strict grader that extracts only the tagged cells and calls functions would fail `smote_resample()` with `NameError` (5 points, Section 8). Under normal notebook execution (or a grader that runs cells in order) it passes. See §3.
- **Test metric (Section 10, 20 points):** true F1 is **not verified** because `test.csv` has no `is_fraud` column. Point estimate is **F1 ≈ 0.48–0.49**; I put **P(F1 ≥ 0.45) ≈ 0.85** (defensible range 0.75–0.90), **P(0.40–0.45) ≈ 0.13**, **P(0.30–0.40) ≈ 0.02**, **P(< 0.30) ≈ 0**. Expected 20-point score ≈ **19.1/20**. Overall expected ≈ **99/100** under a normal grader; ≈ **94/100** under strict tag-only extraction.

---

## 1. Section-by-section marks table

| # | Section | Max | Expected | Verdict | Evidence |
|---|---|---:|---:|---|---|
| 1 | Read data | 5 | 5 | PASS | `load_data()` returns three DataFrames with 30,000 / 10,000 / 10,000 rows; `test.csv` has `test_id` and no `is_fraud`; no error. |
| 2 | Audit class imbalance / missingness | 5 | 5 | PASS | `audit_data(df_train)` returns exactly `class_counts` (0: 28,959; 1: 1,041), `fraud_rate` = 0.0347, `missing_rate` for all 11 columns. |
| 3 | Visualize training data | 15 | 15 | PASS | `plot_eda` returns a 3-axes figure: class-count bars, overlapping `log1p(amount)` density histograms, fraud-rate-by-product bars; all axes have titles, x/y labels and legends. Cosmetic note: Fig. 1 legend shows one bar handle ("Observed count"), not separate Legitimate/Fraud entries. |
| 4 | Preprocessor | 15 | 15 | PASS | `make_preprocessor()` returns an **unfitted** `ColumnTransformer` with groups named `num` and `cat`: median impute + `StandardScaler` for 7 numeric columns; most-frequent impute + `OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)` for 3 categorical columns. Fit only on train; 10 output features; no unseen categories in provided val/test. |
| 5 | Three classifiers | 10 | 10 | PASS | `make_models()` returns three **unfitted** estimators with exact keys `LogisticRegression`, `DecisionTree`, `RandomForest` and sensible hyperparameters. |
| 6 | Evaluate | 5 | 5 | PASS | `evaluate(name, y, scores, threshold=0.5)` uses `scores >= threshold`, prints name + classification report, returns exactly `{'accuracy','precision','recall','f1'}`. Normal, all-same-score, zero-prediction and one-class-label cases work (`zero_division=0`). Empty input raises (edge case; not notebook-exercised). |
| 7 | Train and evaluate | 10 | 10 | PASS | `train_and_evaulate(...)` fits all three models on train, evaluates on validation at 0.5, plots the bar chart, and returns a DataFrame with exactly `model, accuracy, precision, recall, f1`. Observed validation F1: LR 0.0806, DT 0.4278, RF 0.4488. |
| 8 | SMOTE | 5 | 5 (0 tag-only) | PASS* | `smote_resample()` uses `SMOTENC` on `X_train`/`y_train` only (58k rows; 28,959 each class); validation/test are never passed to `fit_resample`. **Grader caveat:** the function reads globals `X_train`, `y_train`, `NUMERIC_COL`, `FEATURES` from untagged cells; tag-only extraction gives `NameError: NUMERIC_COL`. |
| 9 | Best model + alert threshold | 10 | 10 | PASS* | HGB selected on validation (F1 0.507671; candidates RF 0.4845, SMOTENC_RF 0.4201); `final_scores` are validation probabilities; `choose_threshold(y_val, final_scores)` returns 0.21970600332125884; final validation P 0.5833 / R 0.4494 / F1 0.5077. `choose_threshold` depends on the `precision_recall_curve` import in untagged cell 31. |
| 10 | Test predictions / F1 | 20 | **19.1 (E)** | PASS format; metric probabilistic | CSV has exactly `test_id,predicted_label`; 10,000 unique ids 0..9999; labels in {0,1}; 261 positives; regenerated CSV byte-identical; predictions equal `(final_model.predict_proba(X_test)[:,1] >= alert_threshold)`. True hidden F1 unavailable. See §5. |
| | **Code subtotal (1–9)** | **80** | **80** | | **75/80 only if strict tag-only extraction** (Section 8). |
| | **Metric (10)** | **20** | **19.1 (E)** | | Probability judgement in §5. |

**Verdict on the code part:** **80/80 is deserved** for Sections 1–9 under a normal notebook/Restart & Run All grader. I found no rubric violation, no modified function name/signature/tag, and no leakage. The only way to lose code marks is a procedural tag-only grader that does not establish the notebook globals before calling `smote_resample()` (and, secondarily, one that calls `choose_threshold` in isolation without the cell-31 import).

---

## 2. Execution and reproducibility (actually run)

A fresh `nbclient` kernel was run with cwd set to `review/a1_scratch` (data copied there) using the notebook's own 24 code cells in order. Result: **24/24 code cells executed, zero error outputs, four figures**, and the regenerated `test_predictions.csv` was **byte-identical** to the submitted file.

- Generated CSV sha256: `361b21cbb9f3a1c78948a67b256090c965b517ef2e0256b3494958446953f48f` — same as `submission/Assignment1/test_predictions.csv`.
- Shape (10000, 2); columns exactly `['test_id','predicted_label']`; ids 0..9999 unique; labels `{0: 9739, 1: 261}`.
- Rebuilt `final_model` exactly: `HistGradientBoostingClassifier(categorical_features=[7,8,9], early_stopping=False, l2_regularization=5, learning_rate=0.06, max_iter=300, max_leaf_nodes=15, random_state=42)`.
- `alert_threshold = 0.21970600332125884`.
- Submitted labels equal `(final_model.predict_proba(X_test)[:,1] >= 0.219706...)` exactly (`np.array_equal` = True).
- Validation at the tuned threshold: accuracy 0.9647, precision 0.58333, recall 0.44938, **F1 0.50767**; 312 positives (TP 182, FP 130, FN 223).
- Validation at 0.5: F1 0.45055 (P 0.8723, R 0.3037, 141 positives).
- `test.csv` really lacks `is_fraud` (11 columns: `test_id` + 10 features, no label column). The original zip's `test.csv` is identical; there are no hidden labels in the provided data. **True test F1 is therefore not computable locally.**

Source integrity: completed/submitted notebook sha256 `11cd406ce633470fb3cfdc40c5eea7b3743b8e4e7f2afa03c1330d3809e0d851`; completed/submitted CSV `361b21cb...`; data hashes match the original zip. No writes were made under `Assignment1/` or `submission/`.

---

## 3. Grader-robustness review

Tag layout (same in template and completed): cell 4 = `grader-setup`; cells 9, 12, 18, 21, 27 = `graded-function`. A tag-only simulator executed setup + those five function cells and called them with the standard train DataFrame:

| Cell | Function | Tag-only result | Details |
|---:|---|---|---|
| 4 | imports / setup | OK | `pathlib`, numpy, pandas, matplotlib, sklearn, SMOTENC available. |
| 9 | `audit_data(df)` | PASS | Exact dict keys; 3.47% fraud; correct missingness. |
| 12 | `plot_eda(df)` | PASS | 3 axes, titles, labels, legends; returns `Figure`. Uses attribute access (`df.is_fraud`, `df.transaction_amount`, `df.product_code`) — works for the standard train DataFrame; would fail only on renamed/missing columns. |
| 18 | `make_models()` | PASS | Three unfitted estimators, exact keys. |
| 21 | `evaluate(...)` | PASS | Exactly four keys; normal/all-same-score/one-class cases pass; empty arrays raise. |
| 27 | `smote_resample()` | **FAIL** | `NameError: name 'NUMERIC_COL' is not defined` (and `X_train`/`y_train` are also absent). Under normal notebook execution the function works and returns `(57918, 10)` with balanced labels. |

Additional tag-only/dependency findings:

1. **`choose_threshold` (cell 32) is not tagged.** Executing setup + cell 32 alone defines it, but calling it raises `NameError: precision_recall_curve is not defined`; the import lives in untagged cell 31. Normal notebook execution works (returns 0.219706; all-same scores -> 0.5; one-class labels -> a threshold, no crash). Empty `y/scores` raises inside `precision_recall_curve` before the `len(thresholds)==0` guard.
2. **`load_data` (cell 6) uses `ROOT = Path.cwd()`** defined outside the function. It works from `Assignment1/completed` (or any cwd with `data/`), but tag-only execution from `assignments/` gives `FileNotFoundError: ...\assignments\data\train.csv`. This matches the template's `ROOT = Path.cwd()` pattern; it is only a risk if the grader's cwd lacks the data folder.
3. **`train_and_evaulate`** needs `make_models` and `evaluate` (both tagged) and `pd`/`plt` (setup), so it is callable in a tag-aware grader if those cells are executed; it does not need the X globals because data are passed as arguments.
4. **`make_preprocessor`** (untagged cell 15) works: returns unfitted `ColumnTransformer`, transformer names exactly `['num','cat']`, and fits/transforms train/val/test to (n, 10).
5. **No "empty thresholds" crash for normal non-empty inputs.** All-same scores return 0.5; all-zero scores return 0.0; one-class labels return a threshold. Only truly empty arrays fail.

**Implication:** if the grader executes the notebook (or executes all cells up to each function), the code is clean: **80/80**. If it extracts only the six tagged cells and calls `smote_resample()` directly, **Section 8 loses 5 points (75/80)**; a grader that also calls `choose_threshold` in isolation would additionally fail that call, though cell 32 is untagged.

---

## 4. Correctness / leakage / rubric violations

**No leakage or rubric violation proven.**

- The preprocessor (`SimpleImputer`, `StandardScaler`, `OrdinalEncoder`) is fitted on `X_train` only; `X_val`/`X_test` are `transform`-only.
- `SMOTENC.fit_resample` receives only `X_train`/`y_train`; validation/test prevalence is untouched. Synthetic rows are generated from training rows.
- Model selection and threshold selection use `y_val` only; no test labels exist in `test.csv`. Test predictions use features + `final_model` + `alert_threshold` only.
- Function names, signatures and tags are unchanged from the template:
  `load_data()`, `audit_data(df)`, `plot_eda(df)`, `make_preprocessor()`, `make_models()`, `evaluate(name, y, scores, threshold=0.5)`, `train_and_evaulate(X_train, y_train, X_val, y_val, threshold=0.5)`, `smote_resample()`, `choose_threshold(y, scores)`.
- The HGB final model is an additional model beyond the three required classifiers; Section 9 says "train your own best model", so this is allowed. It is fitted on original training rows, not on SMOTE data; Section 9 does not require SMOTE.
- Validation F1 0.5077 is an **optimistic selection estimate**: the same 10k validation set was used to pick the model (3 candidates) and the threshold, and its fraud prevalence (4.05%) is higher than train (3.47%). This is expected by the rubric (threshold maximised on validation), but it is why the honest generalisation estimate is lower (≈0.48–0.49).
- Environment note: `LogisticRegression` emits `OptimizeWarning: Unknown solver options: iprint` under scipy 1.18.1; it is a warning, not an error, and does not affect the final model/CSV. `requirements.txt` does not pin scipy.
- No correctness bug in the final model, threshold, or CSV generation was found. The only real correctness/robustness nits are the untagged-global dependency, the empty-input edge case, and the cwd/attribute assumptions above.

---

## 5. Metric risk for the 20 F1 points

### 5.1 What is known

- Validation at 0.219706: F1 **0.50767**, P 0.5833, R 0.4494, 312 positives (TP 182 / FP 130 / FN 223).
- Validation at fixed 0.5: F1 **0.45055** (P 0.8723, R 0.3037, 141 positives).
- Test: **261 positives** (2.61%); mean score 0.03333 vs validation 0.03518. OOF at the same threshold has 800 positives / 30,000 = 2.67% — the test positive rate matches the train-like OOF rate much better than the validation rate (3.12%).
- Test score mean is 5.3% lower than validation (ratio 0.947); KS val-vs-test p = 0.0127, AUC 0.494. Product mix is shifted: test has less `C` (10.36% vs 13.26% val) and more `R`/`S`/`H`; χ² p = 8.9e-215, Cramér's V = 0.101.
- Expected test fraud rate using train per-product rates: **3.22%** (MC 95% 3.03–3.44%); using val rates: 3.91%. Train-OOF isotonic calibration of the test scores gives mean predicted prevalence **3.40%**. The test positive rate/score distribution is consistent with a test prevalence around **3.2–3.4%**, not 4%.

### 5.2 Honest 5-fold CV (same preprocessor + HGB config, preprocessor re-fit inside each fold)

Main seed 42, `StratifiedKFold(5, shuffle=True, random_state=42)`:

| Fold | F1-max threshold | F1 @ threshold | Precision | Recall | Positives | F1 @ 0.5 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.289191 | 0.5706 | 0.7881 | 0.4471 | 118 | 0.4912 |
| 1 | 0.225399 | 0.5014 | 0.5960 | 0.4327 | 151 | 0.4015 |
| 2 | 0.288513 | 0.5309 | 0.7414 | 0.4135 | 116 | 0.4898 |
| 3 | 0.293203 | 0.4348 | 0.6140 | 0.3365 | 114 | 0.3869 |
| 4 | 0.316846 | 0.4783 | 0.6814 | 0.3684 | 113 | 0.4058 |
| **mean ± sd** | | **0.5032 ± 0.0515** | | | | **0.4350 ± 0.0511** |

- Main 5-fold F1 range: **0.4348–0.5706**; **1/5 folds (20%) below 0.45**.
- F1 at fixed 0.5: mean **0.4350**; **3/5 folds (60%) below 0.45** — the tuned threshold is doing real work.
- Repeated 5-fold with seeds 2024/7/123/2025: 25 folds, F1 mean **0.5010 ± 0.0349**, range 0.4348–0.5730; **1/25 folds (4%) below 0.45**.
- Evaluating the actual submitted threshold 0.219706 on seed-42 OOF scores: pooled F1 **0.4856** (P 0.5588, R 0.4294, 800 positives); per-fold mean **0.4859 ± 0.0497**; **1/5 folds below 0.45** (fold 3 = 0.4096).
- OOF 10k-threshold / 10k-test simulation (3000 resplits): mean F1 **0.4900 ± 0.0226**; 2.5–97.5% **0.444–0.533**; **P(F1 ≥ 0.45) = 0.957**.
- IPW-reweighted validation to the test product mix: F1 **0.4930** (P 0.581, R 0.428); bootstrap 95% **0.446–0.538**; **P(F1 ≥ 0.45) = 0.965**. At 0.5 the IPW F1 is 0.4310 (P ≥ 0.45 = 0.241).
- Train-OOF-calibrated test-label simulation (assumes the validation-selected threshold and train calibration transfer): mean F1 **0.4922**, 5–95% **0.460–0.524**, **P(F1 ≥ 0.45) = 0.985**. Prevalence sensitivity: at 3.0% prevalence mean F1 0.465 (P ≥ 0.45 = 0.757); at 3.2% 0.479 (0.918); at 3.4% 0.492 (0.985).

### 5.3 Probability-style judgement

The expected F1 is around **0.48–0.49**, comfortably but not enormously above the 0.45 line. The main downside is that the 0.45 threshold is only ~0.035 below the point estimate, and the 2.5th percentile of the OOF 10k simulation is ~0.444 (5th ≈ 0.452); a test prevalence below ~3.0% or additional calibration shift would push more mass into 0.40–0.45.

| Hidden-test F1 | 20-point marks | Judgement |
|---|---:|---:|
| ≥ 0.45 | 20 | **≈ 0.85** (defensible 0.75–0.90) |
| 0.40–0.45 | 15 | ≈ 0.13 |
| 0.30–0.40 | 10 | ≈ 0.02 |
| 0.20–0.30 | 5 | ≈ 0.00 |
| < 0.20 | 0 | ≈ 0.00 |

**Expected 20-point score ≈ 19.1/20.** Overall expected score ≈ **99/100** with a normal notebook grader; the realistic downside is the 15/20 band (≈94/100), not a code failure. The validation-only F1 0.5077 should not be quoted as the expected test F1; it is optimistic by roughly 0.015–0.02.

### 5.4 Cheap improvements tested

- `class_weight='balanced'` HGB: CV F1 mean **0.4891** vs 0.5032 baseline; worse, and at fixed 0.5 it collapses to 0.258. **Do not use.**
- Threshold sensitivity: on validation, F1 is a broad plateau (0.504 at 0.20, 0.508 at 0.2197, 0.497 at 0.24); on OOF, 0.2197 gives 0.4856 and the OOF-optimal 0.29 gives 0.4957. Raising the threshold would gain ~0.01 on train-like data but lose on validation (0.508 → 0.485), so there is no evidence-based improvement; the rubric also says to choose the threshold on validation. **Keep 0.2197.**
- No other change (resampling the final model, ensembling, etc.) was justified by the evidence; not worth over-engineering.

---

## 6. Ranked concrete fixes (only real issues)

1. **P1 — only if the grader is genuinely tag-only: make `smote_resample()` self-contained.** It currently reads `X_train`, `y_train`, `NUMERIC_COL`, `FEATURES` from untagged cells 15–16. A tag-only extraction gets `NameError: NUMERIC_COL` and loses Section 8's 5 points. Fix by calling `load_data()` + `make_preprocessor()` inside the function (cache the result) and defining the column lists locally, or by ensuring the grader executes cells 15–16 before cell 27. Under a normal notebook-execution grader this is unnecessary and the current code is correct.
2. **P2 — edge-case robustness, no expected mark impact: `choose_threshold`.** `precision_recall_curve` is called before the `len(thresholds) == 0` guard, so empty `y/scores` raises; also it depends on the import in untagged cell 31. Add a local import and an empty-input guard returning 0.5 if you want it to survive arbitrary grader inputs; one-class inputs already return a threshold without crashing. Normal and all-same-score inputs already behave correctly.
3. **P3 — robustness/cosmetic: `plot_eda` attribute access.** `df.is_fraud`, `df.transaction_amount`, `df.product_code` work for the standard train DataFrame; bracket access (`df['is_fraud']`, etc.) would survive renamed/odd columns. Fig. 1's legend also has one handle ("Observed count") rather than separate Legitimate/Fraud entries; the rubric only asks for a legend, so this is cosmetic.
4. **P4 — only if the grader's cwd lacks `data/`: `load_data` path.** `ROOT = Path.cwd()` is the template pattern; it works from `Assignment1/completed`. If the grader runs from a directory without `data/train.csv`, it fails. Fix only if the harness cwd is known to differ (e.g., search parent dirs or accept an explicit data path).
5. **Not a fix:** the `OptimizeWarning` from sklearn/scipy is environment noise; pinning scipy would remove it but is not needed for correctness.

---

## 7. Re-check commands and expected outputs

Run from `C:\new\hku\7609\assignments`:

```bat
.venv-a1\Scripts\python.exe review\a1_scratch\run_notebook.py
:: -> "code cells: 24" ... "ERRORS: []"
:: -> "identical to submission (DataFrame.equals): True"
:: -> "byte-identical: True"
:: -> "labels: {0: 9739, 1: 261}"

.venv-a1\Scripts\python.exe review\a1_scratch\reproduce_final.py
:: -> "best_name: HistGradientBoosting"
:: -> "alert_threshold: 0.21970600332125884"
:: -> "pred == submitted labels: True"
:: -> validation @ tuned: accuracy 0.9647, precision 0.58333, recall 0.44938, f1 0.50767
:: -> validation @ 0.5: f1 0.45055

.venv-a1\Scripts\python.exe review\a1_scratch\tag_only_probe.py
:: -> audit_data / plot_eda / make_models / evaluate: OK
:: -> smote_resample: EXCEPTION NameError name 'NUMERIC_COL' is not defined
:: -> choose_threshold alone: EXCEPTION NameError name 'precision_recall_curve' is not defined
:: -> load_data from assignments cwd: FileNotFoundError ...\assignments\data\train.csv

.venv-a1\Scripts\python.exe review\a1_scratch\cv_estimate.py
:: -> main_fold_f1 mean 0.50317, std 0.05150, min 0.43478, max 0.57055, 1/5 below 0.45
:: -> F1 @0.5 mean 0.43503, 3/5 below 0.45
:: -> all 25 folds mean 0.50097, std 0.03494, 1/25 below 0.45
:: -> OOF 10k/10k sim mean 0.48998, P(F1>=0.45)=0.9573
:: -> fixed 0.219706 OOF sim mean 0.48500, P(F1>=0.45)=0.9577

.venv-a1\Scripts\python.exe review\a1_scratch\shift_analysis.py
:: -> OOF pooled @0.219706: f1 0.48561, precision 0.55875, recall 0.42939, positives 800
:: -> IPW validation @0.219706: f1 0.49305, precision 0.58136, recall 0.42803
:: -> IPW bootstrap P(F1>=0.45)=0.9652
:: -> expected test fraud rate (train rates): 0.0322; (val rates): 0.0391
:: -> test positives 261 (2.61%) vs val 312 (3.12%)

.venv-a1\Scripts\python.exe review\a1_scratch\metric_sim.py
:: -> train-OOF calibrated test mean F1 0.4922, P(F1>=0.45)=0.9846
:: -> prevalence 3.0%: mean 0.4649, P>=0.45 0.757
:: -> prevalence 3.2%: mean 0.4785, P>=0.45 0.918
:: -> prevalence 3.4%: mean 0.4922, P>=0.45 0.985
```

All auxiliary artifacts are under `review/a1_scratch/` (`run_notebook.log`, `reproduce_final.log`, `grader_probe.log`, `tag_only_probe.log`, `cv_estimate.log`, `shift_analysis.log`, `metric_sim.log`, plus `.npz`/`.json`). No file under `Assignment1/`, `submission/`, or the zips was modified; source sha256 values are recorded above.
