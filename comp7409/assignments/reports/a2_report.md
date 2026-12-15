# COMP7409A Assignment 2 — correctness & full-marks review

**Submission reviewed:** `submission/Assignment2/Stock-Price-Prediction.ipynb`
**Template / rubric:** `Assignment2/original/COMP7409A-Assignment2/Stock-Price-Prediction.ipynb`
**Reviewer environment:** `.venv-a23/Scripts/python.exe` = Python 3.12.13, torch 2.9.1+cpu,
matplotlib 3.9.4, pandas 2.2.3, scikit-learn 1.6.1, nbconvert 7.17.2, ipykernel 6.29.5
**Scratch artefacts:** `review/a2_scratch/` (no file under `Assignment2/`, `submission/` or the zips was modified)

> **Status of the hidden test:** `test.csv` is *not* provided. The 20-mark metric is therefore
> **estimated**, not verified, in §5 below. Everything in §2–§4 is verified by execution.

---

## 0. TL;DR / verdict

| | Marks |
|---|---:|
| Notebook exercises (sections 1–5 of the brief, 80 marks) | **80 / 80 expected** — 84/84 independent rubric checks PASS, no literal requirement missed |
| Hidden-test RMSE (20 marks) | **20 / 20 expected** — inferred hidden-test RMSE ≈ **1.556 USD** (band ≤ 1.60) |
| **Total** | **≈ 100 / 100** (expected value ≈ 99.3 given the uncertainty in §5.3) |

Key findings:

1. **The notebook reproduces exactly** under “Restart & Run All” in the course venv: best epoch **1**,
   scaled validation MSE **0.00567**, LSTM validation RMSE **1.6637 USD**, persistence **1.6659 USD**,
   first five forecasts `[86.64418 85.696754 86.56178 86.44685 86.54286]`, and *bit-identical* figures
   (identical PNG hashes). All 19 code-cell outputs matched the submitted outputs.
2. **No correctness defects were found.** No leakage, scaler fitted on train only, windows/targets aligned
   exactly with the Section-6 grading snippet, one LSTM layer + one linear layer, sample-weighted loss,
   eval/no-grad validation, independent `deepcopy` checkpoint restore, 1-D USD forecast, correct RMSE,
   two-subplot diagnostics with all required labels/legends.
3. **The framing “validation RMSE 1.6637 is above the 1.60 cut” is a category error.** The 1.60 cut scores
   the *hidden* test, not validation. The validation window (2014-05-15..2015-11-11) contains the Aug-2015
   crash and has persistence RMSE 1.6659. The hidden window that follows is a calmer period.
4. **The hidden test is very likely 2015-11-12..2017-11-10 (504 rows).** This is inferred, not assumed:
   the provided CSVs are a Yahoo-style adjusted AAPL series whose dividend cut-off falls in
   **[2017-11-10, 2018-02-08]** (measured factor matches to 1e-5; the next ex-dividend on 2018-02-09
   would be 0.4% off), the three splits sum to **1637 + 378 + 504 = 2519 = exact trading days in
   2007-11-12..2017-11-10**, and the provided CSVs match a public AAPL calendar *date-for-date*.
5. On that reconstructed hidden window the submitted model scores **1.5564 USD** — 20/20 — with the model
   being persistence + a ≈ +0.07 USD near-constant correction. **Even pure persistence scores 1.5599**, so the
   metric is essentially “did you get the scaling/alignment right”, and this submission did.
6. **Tuning cannot help the metric.** A 108-run sweep over lr ∈ {3e-4,1e-3,3e-3}, weight decay ∈ {0,1e-5,1e-4},
   epochs ∈ {8,12,20,40}, seeds ∈ {42,0,1} gives validation RMSE ∈ [1.6623, 1.6696] — **0/108 runs reach even
   1.64**, let alone 1.60. The architecture is at its floor; the hidden test is nevertheless comfortably in the
   20-mark band because AAPL 2016-2017 is less volatile in USD than the validation period.

Verdict: **submit as is.** Do not “fix” the metric. The only discretionary changes are cosmetic (§8).

---

## 1. Submission integrity

```text
$ sha256sum Assignment2/completed/Stock-Price-Prediction.ipynb submission/Assignment2/Stock-Price-Prediction.ipynb
2110adf28bc747e7cdf66d532447fd131bd2306d0dd6de00d9d3a90ecd0e2858 *Assignment2/completed/Stock-Price-Prediction.ipynb
2110adf28bc747e7cdf66d532447fd131bd2306d0dd6de00d9d3a90ecd0e2858 *submission/Assignment2/Stock-Price-Prediction.ipynb

$ python -c "import hashlib,zipfile; ..."
zip sha256:        2110adf28bc747e7cdf66d532447fd131bd2306d0dd6de00d9d3a90ecd0e2858
submission sha256: 2110adf28bc747e7cdf66d532447fd131bd2306d0dd6de00d9d3a90ecd0e2858
completed  sha256: 2110adf28bc747e7cdf66d532447fd131bd2306d0dd6de00d9d3a90ecd0e2858
```

The zip entry, the `submission/` copy and the `completed/` copy are byte-identical. Cell `id`s and all seven
cell tags are preserved. Execution counts are `1..19` in cell order (a clean Restart & Run All). Files in
`Assignment2/completed/`: `Stock-Price-Prediction.ipynb`, `requirements.txt`, `data/train.csv`,
`data/validation.csv` — no `test.csv`, no leaked hidden data anywhere in the deliverable.

---

## 2. Reproducibility: executed top-to-bottom in the course venv

Because the notebook reads `data/`, a copy was made to scratch first so the protected tree was untouched:

```bash
cd review/a2_scratch
cp ../../Assignment2/completed/Stock-Price-Prediction.ipynb run_completed.ipynb
cp -r ../../Assignment2/completed/data data
../../.venv-a23/Scripts/python.exe -m nbconvert --to notebook --execute \
    run_completed.ipynb --output run_executed.ipynb \
    --ExecutePreprocessor.timeout=900 --ExecutePreprocessor.kernel_name=python3
# [NbConvertApp] Writing 275300 bytes to run_executed.ipynb   (exit 0)
```

`compare_outputs.py` compares **every** output object of the submitted notebook with the re-execution:

```text
code cells in submission: [3,5,6,8,9,11,12,14,15,17,18,19,21,22,24,25,26,27,30]
--- cell i: identical=True   (for all 19 cells)
ALL OUTPUTS IDENTICAL: True
```

Cell 6 figure: `png_chars=63808 sha256=1c1461087f5d4631` in **both** the submitted notebook and the rerun;
diagnostics: `png_chars=120396 sha256=a9dcab10ccd24fcb` in both. Exactly reproducible.

### Reported numbers (submitted output vs rerun)

| Quantity | Submitted | Rerun |
|---|---|---|
| Best epoch | 1 | 1 |
| Scaled validation MSE | 0.00567 | 0.00567 |
| LSTM validation RMSE | 1.6637 USD | 1.6637 USD |
| Persistence validation RMSE | 1.6659 USD | 1.6659 USD |
| First 5 predictions | `[86.64418 85.696754 86.56178 86.44685 86.54286]` | identical |
| `X_train, y_train, X_val, y_val` shapes | (1617,20,1), (1617,), (358,20,1), (358,) | identical |
| Final checks cell | “All final checks passed...” | identical |

### Warnings / errors

* **No cell errors and no in-notebook warnings** in any output. The only stderr during execution was nbconvert’s
  own environment warning (`zmq/_future.py: RuntimeWarning: Proactor event loop ... add_reader`), which is about
  the Windows event loop used by nbconvert’s kernel manager, not about the notebook.
* **Duplicated figure in cell 6 — confirmed.** The cell holds two outputs: a `display_data` (from `plt.show()`
  inside `plot_close`) and an `execute_result` (the returned `fig` that Jupyter auto-displays). Both PNGs are
  byte-identical (`sha256=1c146108…`, 63 808 base64 chars). **Judgement: cosmetic, no marks impact** — the rubric
  only asks for a plot with labelled axes, which is present; the duplication does not change or hide anything.
  Root cause: `plot_close` both calls `plt.show()` and `return fig`. Fix (only if re-running, §8): drop the
  inner `plt.show()`; the returned figure will still render once.

---

## 3. Section-by-section rubric checklist

Every requirement below was checked literally, by executing the notebook’s own definitions and probing them
(`review/a2_scratch/verify_functions.py`, 84 assertions, all PASS; full log in `verify_log.txt`).

### Section 1 — Prepare training/validation windows (15 marks) — **PASS**

| Requirement | Verdict | Evidence |
|---|---|---|
| `plot_close` plots training closes | PASS | 1 line, 1 637 points = `len(df_train)` |
| X axis = trading date | PASS | x data are datetimes, `xlabel='Trading date'` |
| Y axis = adjusted USD | PASS | `ylabel='Adjusted close (USD)'`, values 10–90 USD |
| `fit_scaler(df)` returns fitted `StandardScaler` | PASS | returns `StandardScaler`; `mean_`/`scale_` equal **train** mean/std (atol 1e-10) |
| Scaler fitted on train **only** | PASS | `mean_=43.3567` (train) ≠ val mean `106.806` ≠ train+val mean; source uses `fit_scaler(df_train)` only |
| `transform_close(df, scaler)` → `(n,1)` ndarray | PASS | `(1637,1)` and `(378,1)`; equals manual `(x-μ)/σ` with **train** μ,σ |
| `make_windows` returns tensors, shapes `(n-lookback, lookback, 1)` / `(n-lookback,)` | PASS | `(1617,20,1)/(1617,)`, `(358,20,1)/(358,)` |
| Target = close at `t`; window strictly **before** `t`; no leakage | PASS | ramp test: `X[k]=close[k:k+20]`, `y[k]=close[k+20]` for all k; real data `X_train[0]==train_close[0:20]`, `y_train[0]==train_close[20]`, last timestep ≠ target |

### Section 2 — `CloseLSTM` (10 marks) — **PASS**

| Requirement | Verdict | Evidence |
|---|---|---|
| Exactly one `nn.LSTM` layer | PASS | one `nn.LSTM`, `num_layers=1`, `input_size=1`, `hidden_size=4` |
| Default `hidden_size=4` kept | PASS | `__init__.__defaults__ == (4,)` |
| One linear output layer | PASS | one `nn.Linear(4,1)` |
| Forward uses **last time step** | PASS | `fc(output[:, -1, :])` |
| Prediction = last scaled close + correction | PASS | `x[:, -1, 0] + correction`, max abs diff vs manual recomputation 4e-7 |
| Returns `(batch_size,)` | PASS | `torch.Size([4])` for batch of 4; gradients reach LSTM and linear |

### Section 3 — Train and select a checkpoint (25 marks) — **PASS**

| Requirement | Verdict | Evidence |
|---|---|---|
| `train_one_epoch` updates with Adam + MSE | PASS | `optimizer.step()` per batch; `fit_model` supplies `torch.optim.Adam` + `nn.MSELoss()` |
| Returns **sample-weighted** mean loss | PASS | probe with lr=0 and batches of 64/1/65: returned `1.31434630` = weighted mean `1.31434630` = full-dataset MSE `1.31434631` (diff 1e-8) |
| `validation_mse` in eval mode | PASS | `model.eval()`, `training==False` after call |
| `validation_mse` with `no_grad` | PASS | no gradients accumulated; value equals full-val `MSELoss` to 1e-10 |
| `validation_mse` returns `float` | PASS | Python `float` |
| `fit_model` stores one train + one val loss per epoch | PASS | `len(history['train_mse'])==len(history['val_mse'])==epochs` (tested with epochs=3 and 12) |
| `fit_model` saves independent `deepcopy` of best weights | PASS | `deepcopy(model.state_dict())`; deepcopy snapshot is not aliased to live weights (mutation test) |
| `fit_model` restores best weights and returns `model, history, best_epoch` | PASS | restored val MSE == `min(history['val_mse'])` to 1e-9; `best_epoch == argmin+1`; `best_epoch=1` of 12 (restore matters: last-epoch val MSE is 0.005738) |
| Shuffle windows, keep time order inside windows | PASS | `DataLoader(shuffle=True)`, seeded generator; no shuffling of timesteps |

### Section 4 — `forecast` (10 marks) — **PASS**

| Requirement | Verdict | Evidence |
|---|---|---|
| 1-D ndarray of **USD** predictions | PASS | `ndim=1`, `float32/float64`, finite, range 84.8–126.6 USD on validation |
| Length `n - LOOKBACK` | PASS | 358 = 378 − 20; 484 = 504 − 20 on reconstructed test |
| Aligned with `df["Close"][LOOKBACK:]` | PASS | `forecast[0]` = prediction of window rows 0..19 for target row 20 (verified against manual `model(X_val[0:1])`); `forecast[-1]` targets the last row |
| Uses only filename/scaler/model | PASS | no global `df_val`/`X_val`; works on files of different length (60-row and 120-row probes) |
| Inverse-transforms with the fitted scaler | PASS | `forecast == scaler.inverse_transform(model(X_val))`, max diff 0.0 |

### Section 5 — Evaluate and visualise (20 marks) — **PASS**

| Requirement | Verdict | Evidence |
|---|---|---|
| `rmse = sqrt(mean squared price error)` | PASS | `rmse([1,3],[1,1])=√2`; `sqrt(mean([0,9]))=2.1213`; not mean-of-sqrt; returns float |
| Reports LSTM **and** persistence RMSE in USD | PASS | prints 1.6637 / 1.6659; persistence = `Close[19:-1]` (previous close, correct) |
| `plot_diagnostics` has two subplots | PASS | one figure, 2 axes |
| Loss curves by epoch (train+val) | PASS | x = epochs 1..12, y = `history` arrays |
| `axvline` at selected epoch | PASS | 2-point vertical line at x = `best_epoch` (1) |
| Last 60 validation dates | PASS | 60 points, first 2015-08-19, last 2015-11-11 |
| Dates on x, USD on y | PASS | x = datetime64 axis; y = `Actual` USD (e.g. 110.25) |
| Both axes labelled, legends present | PASS | loss: “Epoch”, “MSE (scaled units)”, legend incl. “Selected epoch 1”; price: “Trading date”, “Adjusted close (USD)”, legend Actual/LSTM/Persistence |
| Figure rendered | PASS | submitted PNG 120396 chars; visually inspected — both panels labelled as above |

### Section 6 — Hidden evaluation (20 marks) — **see §5**

The Section-6 snippet was executed verbatim against the notebook namespace (with a reconstructed hidden test
placed at `data/test.csv`, then deleted):

```text
[grader snippet, reconstructed test.csv] Test RMSE: 1.5564 USD
len(test_forecast) = 484   len(test_close) = 484   ndim = 1   dtype = float32
first 5 predictions: [111.913376 109.03564 108.36231 106.447464 107.26621 ]
```

---

## 4. Correctness deep-dive (things that would actually lose marks)

### 4.1 No temporal leakage — verified

`make_windows` builds `X[k] = close[k:k+20]` and `y[k] = close[k+20]` (i.e. target `t`, window `t-20..t-1`).
A ramp synthetic series proves the exact indexing for every one of the 43 windows; on real data
`X_train[0] == train_close[0:20]`, `y_train[0] == train_close[20]`, and the last timestep never equals the
target. The scaler is fitted on `df_train` only; validation/test are transformed with the train μ,σ.
No future information enters either the scaler or the windows. **No data-snooping, no shuffling across time.**

### 4.2 Checkpoint arithmetic vs the Section-6 grading snippet — verified

The grader does:

```python
df_test = load_close("test.csv")
test_forecast = forecast("test.csv", scaler, model)     # length n-LOOKBACK, 1-D USD
test_close = df_test["Close"].to_numpy()[LOOKBACK:]     # length n-LOOKBACK
test_rmse = rmse(test_close, test_forecast)
```

`forecast` rebuilds `(n-LOOKBACK, LOOKBACK, 1)` windows from the first row of `test.csv`, predicts the target at
row 20 onward, and inverse-transforms. The alignment was checked row-for-row on synthetic test files of
different lengths (60 and 120 rows) and on the reconstructed hidden test: `len(forecast) == len(df['Close'][LOOKBACK:])`,
and `forecast[k]` is the prediction for `df['Close'][LOOKBACK+k]`. **No off-by-one.** A subtle but important
consequence — the first 20 test rows are used only as context, exactly as the grader’s slicing implies — is
handled correctly.

### 4.3 Everything else in the rubric

* `train_one_epoch` **sample-weighting** is exact, including the partial last batch (64/1/65 probe).
* `validation_mse` is eval-mode + `no_grad` + `float`.
* `fit_model` stores one pair of losses per epoch, saves a genuinely independent `deepcopy`, restores it, and
  returns `best_epoch`. `best_epoch=1` is genuine: epoch-1 validation MSE 0.005668 is the minimum; values rise
  to 0.005738 by epoch 12.
* `forecast` is device/dtype-safe (`next(model.parameters())`), calls `model.eval()` and `torch.no_grad()`.
* `rmse` is `float(sqrt(mean((a-p)**2)))` and raises on misaligned shapes (the grader passes aligned arrays).
* Function names, signatures, cell tags: all 12 `def`/`class` signatures are byte-identical to the template,
  all 7 tags (`make-windows`, `close-lstm`, `train-one-epoch`, `fit-model`, `predict-next-close`,
  `validation-rmse`, `plot-diagnostics`) intact.
* Identity fields filled in: `[redacted]` / `[redacted]` (contents assumed correct; not verifiable here).
* No `test.csv` access, no external data, no leftover `TODO`/`NotImplementedError`.

### 4.4 Potential mark risks (all small)

| # | Observation | Impact | Judgement |
|---|---|---|---|
| 1 | Cell 6 renders the *same* figure twice (`plt.show()` + returned `fig`) | none | cosmetic; rubric only requires labelled axes. Fix only with a full re-run |
| 2 | `load_close` adds two `assert`s (`index` unique/monotonic, `Close` finite/positive) | none for the provided/hidden CSVs; would abort evaluation on a pathological `test.csv` | tiny defensive tail risk; could be removed, but any code change requires re-running and re-saving outputs |
| 3 | `torch.use_deterministic_algorithms(True)` set globally in cell 3 | none here (CPU-only model, verified in this env); could raise on exotic backends | low; leave as is (it is why the outputs reproduce bit-exactly) |
| 4 | On the diagnostics plot the LSTM curve is almost entirely hidden under the persistence curve (they differ by ≤ ~0.09 USD) | none | expected and honest for a persistence + tiny-correction model; all three curves are in the legend and code |
| 5 | Two appended cells after Section 6 (method note + self-check asserts) | none; the asserts pass | beneficial documentation; no rule against extra cells |

**Nothing in §4.4 is a rubric violation; none is expected to cost marks.**

---

## 5. The 20-mark metric — what the validation numbers do and do not say

The brief: *“80 marks for the notebook exercises and 20 marks based on the RMSE of a hidden test”*, with bands
≤1.60 → 20, ≤2.05 → 15, ≤2.90 → 10, ≤3.50 → 5, else 0.

The submitted validation RMSE is **1.6637 USD**, which is above 1.60 — but *validation RMSE is not the graded
quantity*. The validation window (2014-05-15..2015-11-11) contains the Aug-2015 sell-off; its persistence RMSE
is 1.6659. The model is persistence + a tiny learned correction (validation improvement 0.0022 USD = 0.13%),
so its score on *any* window equals that window’s persistence RMSE to within ~±0.01 USD. The question that
matters is therefore: **what is persistence RMSE on the hidden window?**

AAPL data is public, and the provided CSVs are an adjusted AAPL series. That lets us reconstruct the hidden
window — carefully, with stated assumptions, and without using any hidden file.

### 5.1 Provenance of the provided series (all measured on public data)

| Check | Result |
|---|---|
| Trading calendar of `train.csv` vs public AAPL (EODHD demo endpoint) | **exact match, 1 637 dates, 0 missing/extra** |
| Calendar of `validation.csv` | **exact match, 378 dates** |
| Prices: one constant `K` maps public adjusted close → provided closes | train: RMSE **0.019 USD** over 1 637 days; validation: RMSE **0.077 USD** over 378 days (2014 only: 0.006) |
| Adjusted-close cut-off implied by the validation CSV | measured `k1 = median(CSV/adj) = 0.9884305`. The public dividend path gives factor(2017-02-16→T) = **0.988441 for T ∈ [2017-11-10, 2018-02-08]** (abs diff 1.0e-5); T = 2017-11-09 gives 0.991995 and T = 2018-02-09 gives 0.984428 (abs diff 4e-3, ~400× worse). **Cut-off lies in [2017-11-10, 2018-02-08]; the 504-row remainder pins the data end to 2017-11-10** |
| Cut-off of the public reference series | plotly's last row (2017-02-16) has adjusted == raw (135.350006), confirming that reference is adjusted to its own last date — the premise of the `k1` cut-off inference |
| Split sizes vs the 10-year span | trading days 2007-11-12..2017-11-10 = **2 519** = **1 637 + 378 + 504** exactly |
| End-point sanity of the reconstruction | reconstructed 2017-11-10 close = **174.6701 USD** vs public raw close **174.6700 USD** (adjusted == raw near the data end, as expected) |

**Conclusion:** the dataset is a 2 519-row (10-year) AAPL adjusted series split 1 637 / 378 / **504**; the
hidden test is, with high confidence, the remaining **504 trading days 2015-11-12..2017-11-10**, 484 of which
are scored (first 20 used as context). This is an inference from public data, not a reading of `test.csv`.

### 5.2 Reconstructed hidden-test score

The reconstruction `Close = public adjusted_close × K` (with K fitted on validation, and validated on train)
was placed at `data/test.csv` and scored with the notebook’s own `forecast`/`rmse` and the *submitted* model:

| Metric on inferred hidden window (484 scored days) | Value |
|---|---:|
| **Submitted LSTM RMSE** | **1.5564 USD** → **20/20** |
| Persistence RMSE (previous close) | 1.5599 USD |
| Correlation between LSTM error and persistence error | 1.0000 |
| Mean signed error, LSTM / persistence | −0.0634 / −0.1298 USD |
| Model correction vs persistence (pred − last close) | mean **+0.066 USD**, std 0.013, max abs 0.087 USD |
| Days LSTM beats persistence | 53.5% |

The model is essentially persistence plus a ≈ $0.07 constant correction — and that is enough, because
**persistence itself scores 1.5599 ≤ 1.60 on this window**. The metric is dominated by getting the scaling,
alignment and inverse transform right, which the submission does.

### 5.3 Sensitivity / probability judgement

The 1.5564 is 0.044 (2.8%) below the 1.60 cut, so the honest question is what could move it. Measured:

| Variation | Result | Band |
|---|---:|---|
| Window length, first L rows (start fixed 2015-11-12) | 60 → **2.15**; 100 → 1.77; 124 → 1.76; 150 → 1.66; **189 → 1.599**; 252 → 1.52; 378 → 1.42; 504 → **1.556** | 10–15/20 if test shorter than ~0.75 y, else 20 |
| Test end date (dataset likely ends 2017-11-10) | 2017-11-10 → 1.556; 2017-12-29 → 1.571; 2018-01-31 → 1.577; **2018-02-08 → 1.651** | 20 up to end-2018-01; 15 only if the file runs into Feb-2018 |
| Price scale mis-calibration | ×0.99 → 1.541; ×1.01 → 1.572; ×1.02 → 1.588; **×1.03 → 1.603** | 15 only if our reconstruction were >2.8% off (measured error ≈0.1%) |
| Unadjusted (raw) closes instead of adjusted | 1.5906 | still 20 (this is hypothetical; the brief says adjusted) |
| Model variant (sweep checkpoints on the same test) | 1.5564 / 1.5566 / 1.5588 / 1.5695 | all 20 |

**Judgement: P(20/20) ≈ 0.85–0.90, P(15/20) ≈ 0.10–0.15, P(≤10/20) < 2%.** The main risk is not the model
(it is robust across every configuration) but the unverifiable assumption that the course’s hidden split is the
504-row remainder; the evidence for that is strong (calendar + count + dividend cut-off) but not proof. If the
course used a shorter hidden window (< ~0.75 y) the score would fall to 15; a window reaching into Feb-2018
would also fall to 15. A scale error big enough to flip the band would have to exceed the measured
reconstruction error by an order of magnitude.

**Honest expected hidden-test RMSE: 1.556 USD** (assumptions: test = 2015-11-12..2017-11-10; same adjusted
series/cut-off as train/validation; grader re-runs the notebook in an equivalent torch environment).

---

## 6. Can ≤1.60 *validation* RMSE be reached? — sweep result: no

Architecture fixed exactly as mandated (one `nn.LSTM`, `hidden_size=4`, one linear, prediction = last scaled
close + correction). Sweep: `learning_rate ∈ {3e-4, 1e-3, 3e-3}` × `weight_decay ∈ {0, 1e-5, 1e-4}` ×
`epochs ∈ {8, 12, 20, 40}` × `seeds ∈ {42, 0, 1}` = **108 runs**; selection by best validation MSE as in the
notebook; metric = validation RMSE in USD. (`review/a2_scratch/sweep.py`, results in `sweep_results.csv`.)

```text
runs: 108
val RMSE USD: min=1.6623 median=1.6643 max=1.6696 mean=1.6644
runs <1.60: 0   <1.64: 0   <persistence 1.6659: 104/108
```

| lr | weight_decay | epochs | seeds | mean val RMSE | min | max |
|---|---|---|---|---|---|---|
| 1e-3 | 0 | 40 | 3 | 1.6637 | 1.6635 | 1.6640 |
| 1e-3 | 1e-5 | 40 | 3 | 1.6638 | 1.6636 | 1.6643 |
| 1e-3 | 1e-5 | 20 | 3 | 1.6639 | 1.6636 | 1.6643 |
| 1e-3 | 0 | 20 | 3 | 1.6639 | 1.6637 | 1.6642 |
| 1e-3 | 0 | 12 (**submitted**) | 3 | 1.6640 | 1.6637 | 1.6642 |
| 3e-4 | 0 | 12 | 3 | 1.6646 | 1.6645 | 1.6648 |
| 3e-3 | 0 | 12 | 3 | 1.6659 | 1.6640 | 1.6696 |

Best single run: 1.6623 (lr 3e-3, wd 0, epochs 40, seed 1, selected epoch 40) — 0.0036 USD better than
persistence and not robust (same setting, other seeds: 1.6642 / 1.6696). Submitted config per seed:
seed 42 → **1.6637 @ epoch 1**; seed 0 → 1.6640 @ epoch 3; seed 1 → 1.6642 @ epoch 4. Across the 108 runs,
`epochs=12` best epochs were `{1:6, 2:3, 3:8, 4:4, 5:4, 11:2}` — early stopping at epoch 1–5 is the norm, not
an accident.

**Conclusion:** ≤1.60 validation RMSE is **not achievable** with the mandated architecture and features: the
whole 108-run box lies in [1.662, 1.670], a 0.4% band, while ≤1.60 would require a 4.0% improvement over
persistence. The task is prediction of next-day AAPL close from 20 closes; the signal is essentially a random
walk, and the one-layer LSTM with 4 hidden units cannot extract more than ~0.2% over persistence.

**Therefore tuning is not a route to the 20 marks** — but none is needed: the hidden window’s persistence level
is already below 1.60, and the model reproduces persistence to within 0.0035 USD.

---

## 7. Marks table

| Section | Max | Expected | Evidence |
|---|---:|---:|---|
| 1. Prepare windows (`plot_close`, `fit_scaler`, `transform_close`, `make_windows`) | 15 | **15** | labelled plot; train-only scaler; (n,1) transform; no-leakage windows/shapes (verified) |
| 2. `CloseLSTM` | 10 | **10** | one LSTM layer, hidden 4, linear, last-step + correction, `(batch,)` |
| 3. Train / select checkpoint | 25 | **25** | sample-weighted loss, eval/no-grad float MSE, per-epoch history, deepcopy + restore, `best_epoch` |
| 4. `forecast` | 10 | **10** | 1-D USD, length n−20, row-aligned with `Close[20:]`, works on new files |
| 5. Evaluate / diagnostics | 20 | **20** | correct RMSE, both numbers printed, 2-subplot figure with axvline, last 60 dates, dates/USD axes, legends |
| **Notebook subtotal** | **80** | **80** | 84/84 independent checks PASS |
| 6. Hidden-test RMSE | 20 | **20** | inferred RMSE **1.5564 USD** (≤1.60); P≈0.85–0.90; sensitivity §5.3 |
| **Total** | **100** | **≈100** | expected value ≈ 99.3 |

---

## 8. Minimal fixes, ranked by expected gain (all optional)

Given the analysis, **no change is expected to add marks**, and any code change requires a full
Restart-and-Run-All plus re-saving outputs so the visible outputs stay consistent with the code. Ranked:

| Rank | Change | Expected gain | Risk of changing |
|---|---|---|---|
| 1 | **Do nothing to the model/training/metric code.** Current hidden score is already in the top band, robust to every sweep checkpoint. | 0 | changing anything can only add risk |
| 2 | Cosmetic only: remove the inner `plt.show()` in `plot_close` (kills the duplicated cell-6 figure) | 0 | none, but needs a re-run; the duplicate costs nothing |
| 3 | Optional tail-risk reduction: drop the two `assert`s from `load_close` (or make them warnings) so an unusual hidden `test.csv` cannot abort Section 6 | ~0 unless `test.csv` is pathological | none; requires re-run |
| 4 | Optional: replace `torch.use_deterministic_algorithms(True)` with `..., warn_only=True` for cross-platform safety | 0 here | changes numeric path; would require re-run and could alter `best_epoch`; **not recommended** unless the grader platform is known to object |

**Do not** change `fit_model`’s defaults, the architecture, the init, or `forecast` — they are correct, the
saved outputs match them, and the hidden score is insensitive to them anyway.

---

## 9. Explicitly “not verified” / limitations

1. **The actual hidden `test.csv` was not available.** §5 is a data-provenance reconstruction from public AAPL
   data (EODHD demo endpoint + `plotly/datasets` `finance-charts-apple.csv`), calibrated on the provided
   train/validation CSVs. It is strong evidence, not a verified score.
2. The exact hidden split (dates/length) is inferred; §5.3 quantifies the sensitivity.
3. University number / name content is taken as given; it cannot be verified here.
4. The grader’s environment (torch build, whether they Restart-and-Run-All, whether extra cells are accepted)
   is unknown. The notebook’s determinism was verified in this venv only; across torch versions the weights may
   differ slightly (hidden RMSE impact ≤ ~0.01 USD, per §5.3).
5. Graders’ strictness on cosmetics (duplicated figure) is a judgement call; no rubric line covers it.

---

## Appendix A — commands used (exact)

```bash
# NOTE: `python` below = /c/new/hku/7609/assignments/.venv-a23/Scripts/python.exe
# 1) integrity
sha256sum Assignment2/completed/Stock-Price-Prediction.ipynb submission/Assignment2/Stock-Price-Prediction.ipynb
python -c "import hashlib, zipfile; z=zipfile.ZipFile('COMP7409A_Assignments_1_2_3_Submission.zip'); ..."

# 2) Restart & Run All in a copy (protected trees untouched)
cd review/a2_scratch && cp ../../Assignment2/completed/Stock-Price-Prediction.ipynb run_completed.ipynb
cp -r ../../Assignment2/completed/data data
../../.venv-a23/Scripts/python.exe -m nbconvert --to notebook --execute run_completed.ipynb \
    --output run_executed.ipynb --ExecutePreprocessor.timeout=900 --ExecutePreprocessor.kernel_name=python3
../../.venv-a23/Scripts/python.exe compare_outputs.py        # ALL OUTPUTS IDENTICAL: True

# 3) literal rubric verification (executes the notebook's own code cells, then probes each function)
MPLBACKEND=Agg ../../.venv-a23/Scripts/python.exe -u verify_functions.py   # 84 checks, 84 PASS

# 4) hyper-parameter sweep (108 runs)
MPLBACKEND=Agg ../../.venv-a23/Scripts/python.exe -u sweep.py              # SWEEP DONE, 108 runs

# 5) hidden-test inference (public data, no hidden file)
curl -sS -o aapl_plotly.csv "https://cdn.jsdelivr.net/gh/plotly/datasets@master/finance-charts-apple.csv"
curl -sS -o eodhd.json "https://eodhd.com/api/eod/AAPL.US?from=2015-11-12&to=2017-11-10&api_token=demo&fmt=json&period=d"
curl -sS -o aapl_eodhd_full.csv "https://eodhd.com/api/eod/AAPL.US?from=2007-01-01&to=2018-12-31&api_token=demo&fmt=json&period=d"
MPLBACKEND=Agg python -u pin_hidden_window.py        # cut-off ∈ [2017-11-10, 2018-02-08]; 1637+378+504 = 2519
MPLBACKEND=Agg python -u reconstruct_series.py       # Test RMSE: 1.5564 USD
MPLBACKEND=Agg python -u sensitivity.py              # window/scale/model sensitivity
MPLBACKEND=Agg python -u extended_window.py          # end-date sensitivity
# end-to-end grader simulation: copy reconstructed series to data/test.csv, run notebook cells + Section-6 snippet
#   -> Test RMSE: 1.5564 USD, len 484, ndim 1
```

## Appendix B — artefacts in `review/a2_scratch/`

| File | Purpose |
|---|---|
| `run_completed.ipynb`, `run_executed.ipynb` | copy of the submission and its Restart-&-Run-All re-execution |
| `compare_outputs.py` | cell-by-cell output comparison (text, PNG hashes) |
| `verify_functions.py`, `verify_log.txt`, `verify_stdout.log` | 84 literal rubric checks (84 PASS) |
| `sweep.py`, `sweep_results.csv`, `sweep_curves.npz`, `sweep_stdout.log` | 108-run hyper-parameter sweep |
| `pin_hidden_window.py`, `reconstruct_series.py`, `sim_hidden_test*.py`, `sensitivity.py`, `extended_window.py` | public-data reconstruction of the hidden window and its sensitivity |
| `aapl_plotly.csv`, `eodhd.json`, `aapl_eodhd_full.csv`, `hidden_test_estimates.csv` | public price data used for the estimate |
| `fig_cell6_0/1.png`, `fig_cell27_0.png` | extracted figures, visually inspected |
