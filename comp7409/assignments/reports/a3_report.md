# Review: COMP7409A Assignment 3 — RL-Trading

Paths in this report are relative to `C:\new\hku\7609\assignments`.

**Reviewer:** a3-reviewer (delegated)
**Artifact under review:** [`Assignment3/completed/RL-Trading.ipynb`](Assignment3/completed/RL-Trading.ipynb) (identical to [`submission/Assignment3/RL-Trading.ipynb`](submission/Assignment3/RL-Trading.ipynb))
**Template / rubric:** [`review/A3_original_RL-Trading.txt`](review/A3_original_RL-Trading.txt)
**Completed dump:** [`review/A3_completed_RL-Trading.txt`](review/A3_completed_RL-Trading.txt)
**Verdict:** **100/100 is realistic.** All eight rubric items are met literally; the only material risk is presentational (Q6's A2C row is identical to the always-Sell row). I found no correctness defect and no protocol violation.

No file under `Assignment3/`, `submission/`, or the zips was modified. All scratch artifacts are under [`review/a3_scratch/`](review/a3_scratch/).

---

## 1. Marks table

| Q | Max | Expected | Evidence (verified, not inferred) |
|---|---:|---:|---|
| Q1 | 10 | **10** | `load_market` parses `Date`, sorts, resets index; asserts required columns present, no missing values, unique dates, finite numerics, positive `Close`; prints 1000 rows and date range; displays 5-row head; labelled Close-vs-Date plot (title, x/y labels, legend) is in the saved output. |
| Q2 | 10 | **10** | `make_env(bounds)` creates `stocks-v0` with the supplied `market`, `WINDOW=5`, `frame_bound`; `last_observation_values` returns the last price and difference; checkpoint output is exactly `(5,2)`, `193.3876190185547`, `-6.584747314453125`, with the two template assertions passing. |
| Q3 | 15 | **15** | `run_episode` uses the five-return API, seeds the action space, samples for `policy=None` and calls `policy(obs)` otherwise, stops on `terminated or truncated`, records exactly `action/reward/total_reward/total_profit` (totals from `info`), returns a DataFrame, and closes in `finally`; checkpoint gives 249 steps and final wealth `0.4235411783993075`, matching the expected `~0.4235`. |
| Q4 | 10 | **10** | `round_trip` returns `(exit-entry, (1-buy_fee)*(1-sell_fee)*exit/entry, 100*(multiplier-1))`; output `(0.20000000000000284, 0.9870201000000001, -1.2979899999999933)` matches the required values and both `np.isclose` checks. |
| Q5 | 20 | **20** | `train_agent` uses `A2C('MlpPolicy', env, seed=42, device='cpu')`, `model.learn(total_timesteps=5000)`, closes the env in `finally`, and returns the model; `predict_action` uses `deterministic=True` and returns a Python `int`. Checkpoint prints `5000` and deterministic action `0`; final cell asserts `model.num_timesteps == 5000`. |
| Q6 | 15 | **15** | `compare_policies` runs A2C (deterministic via `predict_action`), Sell (`0`), Buy (`1`), and Random (`policy=None`, seed 42) on `TEST` through `run_episode`; returns the exact four required columns/rows; computes `100*(wealth-1)`; plot is a bar chart of wealth multipliers with a labelled dashed `axhline(1.0)` and visible legend. Table reproduced exactly (see §3). |
| Q7 | 10 | **10** | `observation_path` creates a `VALIDATION` env, resets with seed 42, stores the initial observation plus each next observation in order, stops early on either flag, closes in `finally`, and returns `np.stack`; output shape `(11,5,2)` and `Sell == Buy` both pass. |
| Q8 | 10 | **10** | `one_step_advantage` converts all array inputs, computes `reward + np.where(terminated, 0, gamma*next_value)`, returns `(target, target-value)` as arrays; both checkpoint targets/advantages and the additional terminal-mask check pass exactly. |
| **Total** | **100** | **100** | All rubric bullets are implemented and produce the expected outputs. |

**Residual risk:** Q6's A2C row is `total_reward=0.0`, `wealth=1.0`, exactly the same as the always-Sell row. This is *not* a broken or empty episode; it is the trained A2C's genuine deterministic policy (Sell on all 249 test steps). Section 4 proves this from the installed environment source and a full rerun. A grader who understands the environment should accept it; the rubric explicitly awards marks for correct code and outputs, not for profit.

---

## 2. What was executed and how

All commands were run from `C:\new\hku\7609\assignments\Assignment3\completed` with the required interpreter, so `data/msft_2019_2024.csv` resolves.

```bash
# Fast checks: Q1, Q2, Q3 random episode, Q4, Q6 fixed policies, Q7, Q8
MPLBACKEND=Agg ../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/verify_quick.py

# Full scripted "Restart & Run All" of every code cell, including A2C training
MPLBACKEND=Agg ../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/repro_run_all.py

# Three independent A2C training replicates (threads=1), plus threads=2 and 4 variants
../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/repro_train_only.py b
../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/repro_train_only.py c
NTHREADS=2 ../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/repro_threads.py th2
NTHREADS=4 ../../.venv-a23/Scripts/python.exe ../../review/a3_scratch/repro_threads.py th4
```

Environment actually used:

```text
Python 3.12.13
stable-baselines3 2.7.1
gymnasium 1.2.3
gym-anytrading 2.0.0
torch 2.9.1+cpu
pandas 2.2.3 / numpy 1.26.4 / matplotlib 3.9.4
```

This matches [`Assignment3/completed/requirements.txt`](Assignment3/completed/requirements.txt) except the Python patch version (3.12.13 vs the template's tested 3.12.7; both are Python 3.12).

---

## 3. Reported numbers: expected vs reproduced

`verify_quick.py` and `repro_run_all.py` reproduced every reported number. Full values are in [`review/a3_scratch/quick_results.json`](review/a3_scratch/quick_results.json) and [`review/a3_scratch/repro_summary.json`](review/a3_scratch/repro_summary.json).

| Check | Template/reported expectation | Reproduced value | Result |
|---|---|---|---|
| Rows / date range | 1000; `2020-09-16` to `2024-09-06` | `1000`; `2020-09-16` to `2024-09-06` | exact |
| Q1 uniqueness / positivity / missing | all true | unique `True`, `Close>0` `True`, missing `0` | exact |
| Q2 observation shape / price / diff | `(5,2)`; `193.3876190185547`; `-6.584747314453125` | `(5,2)`; `193.3876190185547`; `-6.584747314453125` | exact |
| Q3 validation random steps / wealth | 249; `~0.4235` | `249`; `0.4235411783993075` | exact |
| Q3 head (first 5 rows) | `0,1,1,0,0`; `0,0,0,-7.338531,0`; `1.0,1.0,1.0,0.955837,0.955837` | same values (full precision `0.955836775050301`) | exact at displayed precision |
| Q4 `round_trip(100,100.2,.005,.01)` | `(0.2, 0.9870201, -1.29799)` | `(0.20000000000000284, 0.9870201000000001, -1.2979899999999933)` | `np.isclose` |
| Q5 timesteps / deterministic action | 5000; 0 | `5000`; `0` | exact |
| Q6 A2C | `0.0 / 1.0` (saved) | `0.0 / 1.0`; 249/249 actions `0` | exact |
| Q6 Sell | `0.0 / 1.0` | `0.0 / 1.0` | exact |
| Q6 Buy | `0.0 / 1.201630` | `0.0 / 1.2016297562283578` | exact |
| Q6 Random | `64.447479 / 0.420874` | `64.44747924804688 / 0.4208736977844794` | exact |
| Q7 shape / Sell==Buy | `(11,5,2)`; match | `(11,5,2)`; `np.allclose` `True` | exact |
| Q8 target / advantage | `[3.25,1.08,-1.]`; `[1.25,.08,-1.5]` | `[3.25,1.08,-1.0]`; `[1.25,0.08000000000000007,-1.5]` | exact |
| Q8 terminal mask | `[2.,-1.]`; `[1.5,-4.]` | `[2.,-1.]`; `[1.5,-4.]` | exact |

Additional internal checks:

- For the random validation episode, `np.cumsum(reward)` equals the `info['total_reward']` column exactly (`True`), and the last value equals the sum of rewards. This confirms `run_episode` is not fabricating or misaligning totals.
- The saved Q3 head is consistent with the environment's position flipping: step 1 Sell while Short (no trade), step 2 Buy while Short (flip to Long), step 3 Buy while Long (no trade), step 4 Sell while Long (close, reward `-7.338531`, wealth `0.955837`).
- The Buy row is `0.995 * 0.99 * 400.8975525 / 328.6404419 = 1.201629756237633` in float64, matching the env's float32 `1.2016297562283578` to ~1e-11; this is the environment's default 0.5% ask and 1% bid fee formula applied at the forced close on the last test tick. See §4.

---

## 4. Q6 semantic check: why A2C and Sell are both exactly `1.000000`

This section is based on the installed package source at [`.venv-a23/Lib/site-packages/gym_anytrading/envs/`](.venv-a23/Lib/site-packages/gym_anytrading/envs/) and on direct environment probes.

### 4.1 Environment mechanics

- **Actions:** `Sell = 0`, `Buy = 1` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 10–12).
- **Positions:** `Short = 0`, `Long = 1` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 15–17).
- **Reset:** `_position = Positions.Short`, `_total_reward = 0.`, `_total_profit = 1.` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 65–68). So the account starts **short** with wealth multiplier **1.0**.
- **Trade only on a flip:** a trade occurs only for `Buy` while `Short`, or `Sell` while `Long` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 92–101). `Sell` while already `Short` is a no-op; `Buy` while already `Long` is a no-op. The flip happens *after* reward and profit are computed.
- **Reward:** `StocksEnv._calculate_reward` only adds a price difference when a trade closes a **Long** position (`if self._position == Positions.Long`) ([`stocks_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/stocks_env.py) lines 28–46). Short-side price moves earn nothing in `total_reward`.
- **Profit/wealth:** `StocksEnv._update_profit` runs when `trade or self._truncated`, and only updates `_total_profit` if the position is `Long` ([`stocks_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/stocks_env.py) lines 48–62):

  ```text
  shares = (_total_profit * (1 - 0.005)) / last_trade_price
  _total_profit = shares * (1 - 0.01) * current_price
  = _total_profit * 0.995 * 0.99 * current_price / last_trade_price
  ```

  Default fees are 1% bid and 0.5% ask ([`stocks_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/stocks_env.py) lines 14–15).
- **Truncation:** each `step` sets `_truncated = True` when `_current_tick == _end_tick` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 84–85), and returns `terminated=False, truncated=True` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) line 111). At that last step `_update_profit` force-closes only a **Long** position.

### 4.2 Why Sell (and A2C) give exactly `1.0`

With `action = 0` (`Sell`) on every step and the initial position `Short`:

1. `Sell` while `Short` is not a trade, so `_calculate_reward` returns 0 every step.
2. `_update_profit` sees `trade=False`; on the final tick it sees `self._truncated=True` but the position is still `Short`, so the `if self._position == Positions.Long` branch is skipped.
3. Therefore `_total_reward` stays `0.0` and `_total_profit` stays exactly `1.0` for all 249 steps.

The A2C row is identical because the trained deterministic A2C policy chooses `Sell` for **all 249 test observations**. I verified this by re-running the submitted code and by inspecting the reconstructed model's action distribution:

- `A2C` deterministic action at the validation checkpoint: `0`.
- On TEST: 249 actions, all `0` (`{0: 249}`); final `total_reward=0.0`, `total_profit=1.0`.
- The policy's Sell probability is ≈`0.7977` on all 250 test observations (min and max agree to 6 decimal places), i.e. the argmax is Sell with a large margin, not a tie or an API accident.

So the A2C row is **not** a copy of the Sell row by mistake: it is what the learned deterministic policy actually does. The Q6 output is legitimate evidence of a degenerate but valid policy.

### 4.3 Why Buy gives `0.0` reward but `1.201630` wealth

Always-Buy enters Long on the first test step (price `328.6404419` at absolute row 751) and holds to the end. No explicit `Sell` ever occurs, so `total_reward` remains `0.0`. At the final (truncated) step, `_update_profit` force-closes the Long at `400.8975525` (absolute row 999):

```text
1.0 * 0.995 * 0.99 * 400.8975525 / 328.6404419 = 1.2016297562
```

This matches the saved `1.201630`. The zero reward plus positive wealth is an environment quirk (reward is only credited on an explicit Long→Short sell; the forced close updates wealth only), not a student error.

### 4.4 Why Random gives positive reward but losing wealth

The random test episode has 249 actions: 124 Sells and 125 Buys. `total_reward = 64.447479` is the sum of gross price differences on explicit Long closes; it ignores fees and ignores short-side moves. `total_profit = 0.420874` compounds the 1.5% round-trip cost and the timing losses. A positive gross reward with a losing wealth multiplier is consistent; the notebook's interpretation markdown correctly distinguishes gross price reward from net wealth.

### 4.5 Is `info['total_profit']` the wealth multiplier, and does `run_episode` mis-report?

- `info` is exactly `{total_reward, total_profit, position}` ([`trading_env.py`](.venv-a23/Lib/site-packages/gym_anytrading/envs/trading_env.py) lines 113–118). `total_profit` starts at `1.0` and is updated as a multiplicative wealth factor; the assignment defines it as the wealth multiplier, and this is consistent.
- Caveat: it is a **realized/closed-trade** multiplier, not mark-to-market. It only changes when a Long is closed (explicitly or forced at truncation). For an always-Short policy it is exactly `1.0`; for a Long held to the end it includes the forced close. That is the environment's own accounting, and the notebook uses it directly as required.
- `run_episode` does **not** mis-report: it appends one row after each `step`, takes `reward` from the step return and `total_reward`/`total_profit` from `info`, stops on `terminated or truncated`, and closes in `finally`. The validation random trace has exactly 249 rows; `cumsum(reward)` equals `total_reward`; the saved head matches the position flips. There is no reset row, which is correct for "one row per step".

**Conclusion:** The Q6 table is legitimate evidence of a real, non-empty 249-step episode. A2C and Sell both give exactly `1.0` because the environment starts Short, Sell-while-Short does nothing, and the A2C policy always sells. A grader should accept this. It is a weak/degenerate trading result, but the rubric explicitly does not require a profit or a non-degenerate policy.

---

## 5. Reproducibility

### 5.1 Full re-execution

I re-executed all 21 code cells in order in a fresh Python process (`repro_run_all.py`), with the same interpreter and `MPLBACKEND=Agg`. Results:

- 21/21 code cells completed without exception.
- Training took 9.2 s (single-threaded CPU), `model.num_timesteps == 5000`.
- Validation deterministic action: `0`.
- A2C on TEST: 249/249 actions `0`; `total_reward=0.0`, `total_profit=1.0`.
- Q6 table, Q3 trace, Q7 paths, Q8 arrays: all identical to the saved notebook.
- The full notebook's displayed outputs (including the two plots) are reproduced; the saved Q1 and Q6 PNGs were extracted and visually inspected: Q1 has title/axes/legend; Q6 has bars and a labelled dashed line at 1.0 with a legend.

### 5.2 Independent training replicates

Three independent threads-1 runs (the full re-execution plus `repro_train_only.py b` and `c`) produced **bitwise identical policy parameters**:

```text
policy state_dict sha256 = 813b78b114bc3046e47dd58a94988bae2460d4ea4785e776fb26ee5e274862e3
```

All three gave validation action `0`, all 249 test actions `0`, and the same Q6 table. This is strong evidence that SB3 A2C with seed 42 and `torch.set_num_threads(1)` is deterministic in this environment.

As a robustness check, runs with `torch.set_num_threads(2)` and `torch.set_num_threads(4)` produced a different parameter hash (`910c5c62...`) but **the same observable behavior**: validation action `0`, all 249 test actions `0`, and the identical Q6 table. Thus the Q6 table is robust to the thread-count pin even if a grader's environment ignores or changes it.

### 5.3 Risk assessment

- **Same environment (the pinned requirements):** reproduced exactly, including bitwise model parameters. A grader rerunning the notebook here should get the same outputs.
- **Different OS/BLAS/torch build:** not verified. Bitwise parameter equality is not guaranteed across builds; tiny floating-point differences could in principle change a borderline action. In this case the Sell margin is large (≈0.798 vs 0.202 on all test observations), so the all-Sell behavior and the Q6 table are likely stable even if training is not bitwise identical.
- **Does it matter?** The notebook is graded as saved; the code is correct and the saved outputs are internally consistent and reproducible in the supplied environment. Cross-machine non-reproducibility would not invalidate the submission. It would only matter if the grader reruns and demands identical numbers, which is not the stated protocol.
- **Not verified:** I cannot verify the original trained model file (it is not submitted; only the notebook outputs are). I reconstructed an equivalent model by re-running the exact code and confirmed every saved output.

---

## 6. Protocol compliance

| Requirement | Finding |
|---|---|
| Fixed splits | `TRAIN, VALIDATION, TEST = (5, 500), (500, 750), (750, 1000)` and `WINDOW = 5` are unchanged from the template; final cell asserts the tuple. |
| Fixed fees | No `trade_fee` assignment anywhere in the notebook; the environment defaults are used. Direct probe: `trade_fee_bid_percent=0.01`, `trade_fee_ask_percent=0.005`. |
| Fixed seeds | `SEED = 42`; `A2C(..., seed=42)`; `env.reset(seed=42)` for checkpoints/validation paths; `run_episode` seeds the action space with 42; random test policy uses seed 42. |
| Test protocol | `compare_policies(model, TEST)` uses deterministic A2C, always Sell, always Buy, and one random run with seed 42; one row per policy; return percent `100*(wealth-1)`; labelled hline at 1.0. The A2C model is trained only on `TRAIN` and the test comparison occurs after training. |
| No test-driven revision | `train_agent` uses `make_env(TRAIN)` only; there is one training call, no retraining/selection loop, and the test comparison is computed once. The added final cell only re-checks arithmetic/protocol and does not retrain. Code structure is consistent with "test outcomes were not used to revise the agent"; human intent cannot be proven from the artifact, but there is no contrary code path. |
| Data integrity | `sha256(Assignment3/completed/data/msft_2019_2024.csv) = 0c2b4583a83bd37a5536351db155caf9beefeaf631665f6227674fb918a04de7`, matching the CSV inside the original `COMP7409A-Assignment3.zip`. 1000 rows; dates unique; Close positive. |
| Student details | Markdown cell 0: `University number: **[redacted]**`, `Full name: **[redacted]**`; no `[fill in]` remains. `提交说明.txt` matches. |
| Sequential execution | The notebook has 21 code cells in document order with `execution_count` exactly `1,2,...,21`, no gaps, no `error` outputs, and the final cell's "All final checks passed..." output is present. This is consistent with Restart & Run All. |
| Submission contents | `COMP7409A_Assignments_1_2_3_Submission.zip` contains only A1 notebook + test_predictions.csv, A2 notebook, and A3 notebook (no data/model files). The A3 notebook inside the zip has the same sha256 as the submitted/completed copy (`8a63ffb3...`). |

**Artifact hashes:**

```text
RL-Trading.ipynb (completed/submission/zip): 8a63ffb307803de86a727389bf4a7b5ddf142249935fe467fd7e9275a6190523
COMP7409A_Assignments_1_2_3_Submission.zip:  1ee96df22271a091e13641b94b55e5a82812c59e173cb669c6f916d43c1bdc67
data/msft_2019_2024.csv:                     0c2b4583a83bd37a5536351db155caf9beefeaf631665f6227674fb918a04de7
```

---

## 7. Concrete fixes, ranked

**No correctness fix is required.** The following are optional, in priority order:

1. **Optional clarity (low risk, no code/output change):** add one sentence to the Q6 markdown or interpretation: "A2C's deterministic policy selects Sell on all 249 TEST steps, so its row coincides with always-Sell; the episode is a non-empty 249-step episode, and the equality follows from the environment's Short initial position and 1.0 starting wealth." This preempts the only plausible grader confusion. It changes only markdown, but if edited, re-export the notebook, rebuild the submission zip, and re-check the notebook hash.
2. **Optional evidence (not recommended):** print the A2C test action counts (e.g. `{0: 249}`) in Q6. This makes the degeneracy explicit but requires a fresh run and a new saved output; the current notebook already has enough evidence, and a rerun adds risk for no rubric benefit.
3. **Do not** retrain for a "better" A2C, change the 5,000 timesteps, change fees/seeds/splits, or use test results to select another model. Those would violate the fixed protocol and could invalidate Q5/Q6.
4. **Do not** submit model files, CSVs, or extra reports; the current single-notebook submission complies.

---

## 8. Limitations / not verified

- I verified the literal rubric wording from the template; I did not see the official grader's hidden checks or item-level tolerance. A grader could still interpret Q6 differently, but the wording supports full marks.
- I did not verify human intent (whether the student looked at test results before finalizing the model); I verified there is no code path that uses test data for training, selection, or revision.
- Cross-machine (different OS/BLAS/torch build) bitwise reproducibility was not verified. Same-environment reproducibility is verified; the observable Q6 behavior is also robust to 2/4-thread variants.
- Execution counts and outputs strongly indicate a Restart & Run All, but I cannot prove the UI action itself; I did reproduce all 21 cells in order in a fresh process with identical results.

---

## Appendix: scratch artifacts

| Path | Purpose |
|---|---|
| [`review/a3_scratch/verify_quick.py`](review/a3_scratch/verify_quick.py) | Fast reproduction of all non-training numbers. |
| [`review/a3_scratch/quick_results.json`](review/a3_scratch/quick_results.json) | Full precision results of the fast checks. |
| [`review/a3_scratch/repro_run_all.py`](review/a3_scratch/repro_run_all.py) | Scripted Restart & Run All; saves model to scratch. |
| [`review/a3_scratch/repro_summary.json`](review/a3_scratch/repro_summary.json) | Full rerun summary: 21/21 cells, 5000 steps, all-Sell A2C, Q6 table. |
| [`review/a3_scratch/repro_train_only.py`](review/a3_scratch/repro_train_only.py) | Independent A2C training replicates. |
| [`review/a3_scratch/repro_train_b.json`](review/a3_scratch/repro_train_b.json), [`review/a3_scratch/repro_train_c.json`](review/a3_scratch/repro_train_c.json) | Bitwise-identical replicate results. |
| [`review/a3_scratch/repro_threads.py`](review/a3_scratch/repro_threads.py) | Thread-count robustness variant. |
| [`review/a3_scratch/nb_images/cell4_out2.png`](review/a3_scratch/nb_images/cell4_out2.png), [`review/a3_scratch/nb_images/cell22_out1.png`](review/a3_scratch/nb_images/cell22_out1.png) | Extracted Q1 and Q6 plots, visually checked. |

**Bottom line:** I would award **100/100**. The only thing worth doing is an optional one-sentence clarification that A2C is always Sell on TEST so its row is expected to equal Sell; no code change is needed.
