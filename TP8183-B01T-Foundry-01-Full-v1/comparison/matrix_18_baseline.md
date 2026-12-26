# TP8183-B01T-Foundry-01 — Measured 18-Case Main Matrix (Baseline)

Measured on unmodified `ACPCore.sol` (`cfd801d9`) with `TP8183LabEvaluator` (guard enabled).
Notation: `C` = COMPLETE, `R` = REJECT, `F` = REFUND; number = logical tick (`block.timestamp - 1800000000`).

| Case | Immediate (Measured) | Cutoff / window (Measured) | Until settlement (Measured) | Raw Evidence (imm / win / until) |
|---|---|---|---|---|
| A1 | `C90` (COMPLETE@90) | `C97` (COMPLETE@97) | `C97` (COMPLETE@97) | `raw/job_000.jsonl` / `raw/job_001.jsonl` / `raw/job_002.jsonl` |
| B1 | `C90` (COMPLETE@90) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_003.jsonl` / `raw/job_004.jsonl` / `raw/job_005.jsonl` |
| B2 | `R90` (REJECT@90) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_006.jsonl` / `raw/job_007.jsonl` / `raw/job_008.jsonl` |
| C1 | `F101` (REFUND@101) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_009.jsonl` / `raw/job_010.jsonl` / `raw/job_011.jsonl` |
| D1 | `C90` (COMPLETE@90) | `C97` (COMPLETE@97) | `F101` (REFUND@101) | `raw/job_012.jsonl` / `raw/job_013.jsonl` / `raw/job_014.jsonl` |
| D2 | `C90` (COMPLETE@90) | `C97` (COMPLETE@97) | `F101` (REFUND@101) | `raw/job_015.jsonl` / `raw/job_016.jsonl` / `raw/job_017.jsonl` |
| D3 | `C90` (COMPLETE@90) | `C97` (COMPLETE@97) | `F101` (REFUND@101) | `raw/job_018.jsonl` / `raw/job_019.jsonl` / `raw/job_020.jsonl` |
| D4 | `C90` (COMPLETE@90) | `C97` (COMPLETE@97) | `C97` (COMPLETE@97) | `raw/job_021.jsonl` / `raw/job_022.jsonl` / `raw/job_023.jsonl` |
| E1 | `C90` (COMPLETE@90) | `C95` (COMPLETE@95) | `C95` (COMPLETE@95) | `raw/job_024.jsonl` / `raw/job_025.jsonl` / `raw/job_026.jsonl` |
| E2 | `R90` (REJECT@90) | `R97` (REJECT@97) | `R97` (REJECT@97) | `raw/job_027.jsonl` / `raw/job_028.jsonl` / `raw/job_029.jsonl` |
| E3 | `C90` (COMPLETE@90) | `C95` (COMPLETE@95) | `C95` (COMPLETE@95) | `raw/job_030.jsonl` / `raw/job_031.jsonl` / `raw/job_032.jsonl` |
| E4 | `C90` (COMPLETE@90) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_033.jsonl` / `raw/job_034.jsonl` / `raw/job_035.jsonl` |
| E5 | `R90` (REJECT@90) | `R95` (REJECT@95) | `R95` (REJECT@95) | `raw/job_036.jsonl` / `raw/job_037.jsonl` / `raw/job_038.jsonl` |
| F1 | `C90` (COMPLETE@90) | `C95` (COMPLETE@95) | `F101` (REFUND@101) | `raw/job_039.jsonl` / `raw/job_040.jsonl` / `raw/job_041.jsonl` |
| F2 | `C90` (COMPLETE@90) | `C95` (COMPLETE@95) | `C95` (COMPLETE@95) | `raw/job_042.jsonl` / `raw/job_043.jsonl` / `raw/job_044.jsonl` |
| G1 | `F101` (REFUND@101) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_045.jsonl` / `raw/job_046.jsonl` / `raw/job_047.jsonl` |
| G2 | `C90` (COMPLETE@90) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_048.jsonl` / `raw/job_049.jsonl` / `raw/job_050.jsonl` |
| G3 | `C85` (COMPLETE@85) | `F101` (REFUND@101) | `F101` (REFUND@101) | `raw/job_051.jsonl` / `raw/job_052.jsonl` / `raw/job_053.jsonl` |
