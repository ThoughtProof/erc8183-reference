# TP8183-B01T · Foundry 01
## Independent comparison of the 18 timing traces

26 December 2026 · Evidence packet v2 · Reference v0.4 · External review pending · Production HOLD

**Review question.** Do the observed operation and tick match the [18 published traces](https://github.com/ThoughtProof/erc8183-reference/tree/cfd801d93d3f83d197ad4e8105709dcf03d92fb4/TP8183-B01T-v0.4) in each of the three policies? For a blind comparison, record your predictions from the public rules before reading the results below. Please identify discrepancies by trace, policy, tick and observed reason.

This data-only packet contains archived measurements from two local Foundry runs. The evidence review rechecked those files with Python. No new EVM execution took place. The original laboratory project is separate. The target was the lab evaluator paired with the ThoughtProof fork of ACPCore at commit `cfd801d93d3f83d197ad4e8105709dcf03d92fb4`. These results apply to the specified inputs and call order. They do not establish general ERC-8183 conformance, signature validity, independent judgment, caller availability, transaction inclusion or production safety.

### Measured outcomes

C means completion and payment to the provider. R means rejection and return of funds to the client. F means an explicit expiry refund to the client. The number is the logical tick, with zero at block timestamp 1800000000. The three policies correspond to `immediate`, `window` and `untilSettlement` in that order.

| Trace | Immediate | Cutoff | Until settlement |
|---|---|---|---|
| A1 | C90 | C97 | C97 |
| B1 | C90 | F101 | F101 |
| B2 | R90 | F101 | F101 |
| C1 | F101 | F101 | F101 |
| D1 | C90 | C97 | F101 |
| D2 | C90 | C97 | F101 |
| D3 | C90 | C97 | F101 |
| D4 | C90 | C97 | C97 |
| E1 | C90 | C95 | C95 |
| E2 | R90 | R97 | R97 |
| E3 | C90 | C95 | C95 |
| E4 | C90 | F101 | F101 |
| E5 | R90 | R95 | R95 |
| F1 | C90 | C95 | F101 |
| F2 | C90 | C95 | C95 |
| G1 | F101 | F101 | F101 |
| G2 | C90 | F101 | F101 |
| G3 | C85 | F101 | F101 |

All 54 baseline outcomes match the reference. The two archived runs agree on the canonical files and all 123 raw files per run. Each log records 123 passing tests across 111 jobs with 637 steps, plus 12 separate admission checks. Of the admissions, five succeeded and seven reverted with `EVAL: INSUFFICIENT_TIME`.

### E4 and the three additional controls

At tick 90 the backup returned YES. Immediate settled then in both variants. Both waiting policies reached the following outcomes.

| Test | Tick 100 | Tick 101 | Final units held by client / provider / escrow |
|---|---|---|---|
| Baseline | Evaluator refused settlement with `EVAL: SETTLEMENT_CLOSED` | Explicit claim succeeded | 100 / 0 / 0 |
| Paired timing control | Core completed the job | Claim reverted with `ACPCore: no escrowed funds to refund` | 0 / 100 / 0 |
| No claim, one per waiting policy | Same evaluator refusal | Read only, still Submitted | 0 / 0 / 100 |

The paired timing control omitted the evaluator's settlement deadline check. Only E4 under the two waiting policies changed. The other 52 outcomes were identical. In a separate wrong-caller control the core refused the relayer at tick 100 with `ACPCore: only evaluator`. It left all 100 units in escrow. The different revert reasons distinguish these paths even when balances are identical.

Credit to @babyblueviper1 for G1, G2, the E4 control, explicit claims and revert checks. ThoughtProof contributed G3.

### Where to verify each result

- `outcomes.csv` lists the measured baseline and paired outcomes, the raw evidence filenames and first log line for each test. The file uses the first change in core status to identify each terminal operation. The second run yields the same index.
- `input/testplan/inputs.json` is the original event plan. Each `run-*` directory contains the original raw records, `forge-test.log`, canonical `steps.jsonl` and `admission.jsonl`, and the archived `audit.log`. An entry's step index starts at zero. Log and file line numbers start at one. For E4 see jobs 033–035, 087–089, 108–110. Balances are ordered client, provider, escrow.
- `read-index.csv` maps all 224 observations to the raw row and the decoded return in the corresponding Forge log. Each run contains 110 expiry checks and two other observations.
- `freeze/toolchain.json` contains the reported compiler and Foundry details. [Evidence notes](NOTES.md) document provenance, the read-data limitation, the constructor label and audit commands for holders of the full submission.

### Check this packet

From the directory containing this file, run the following locally.

```sh
set -eu
shasum -a 256 -c SHA256SUMS
cmp run-1/steps.jsonl run-2/steps.jsonl
cmp run-1/admission.jsonl run-2/admission.jsonl
diff -qr run-1/raw run-2/raw
```

**Evidence limit.** The read records preserve a three-word summary. The full original ABI bytes returned by `getJob` are unavailable. All 224 summaries agree with the decoded job data and the recorded block times. The outcome comparison passes. Full acceptance under the original raw-data requirement remains partial.
