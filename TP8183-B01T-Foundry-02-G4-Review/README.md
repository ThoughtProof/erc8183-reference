# ERC-8183 · G4 at the settlement deadline

**ThoughtProof · 27 December 2026 · Foundry-02 · Offline review copy**

Federico (@babyblueviper1) proposed G4 and identified the missing coverage on the rejection path in his [review of the earlier traces](https://github.com/babyblueviper1/invinoveritas/tree/136e9bd3319bdc6361f22e2d3222eaaa42a4ae6b/examples/erc8183-backup-timing-20261226). His [record 629](https://api.babyblueviper.com/ledger/629) concerns that earlier check. ThoughtProof ran the new local experiment. This package makes the recorded steps available for independent review.

## Start with the records

To reconstruct outcomes independently, open **main/run-1/raw/** and **main/run-2/raw/** first. The first line of each JSONL file identifies the job, policy and roles. Subsequent lines record individual steps. The first transition out of Submitted identifies the operation and tick. Check the Core event, reason or raw revert bytes, transfer, and resulting balances separately.

| Record | Location |
|---|---|
| Original 18 traces and their published expectations | reference/v0.4/vectors.json and expected.json |
| Separate G4 extension and main job plan | main/plan/G4.json and inputs.json |
| Follow-up controls | controls/plan/kontrollen.json and controls/run-1/raw/ or controls/run-2/raw/ |
| Full Forge test traces | forge-test.log in each of the four run directories |
| Frozen Solidity test projects, configuration, libraries and licenses | main/project/ and controls/project/ |
| Optional record checker | check.py at the root |

Each number below identifies the three-digit suffix in job_NNN.jsonl. File numbers 054–110 were reserved for earlier work. Within a job, the Core job ID is 1 because every test starts from fresh state.

| Pair | Baseline | Negative control |
|---|---|---|
| G4 · Immediate | 111 | 168 |
| G4 · Cutoff | 112 | 169 |
| G4 · Until settlement | 113 | 170 |
| E4 · Immediate | 033 | 147 |
| E4 · Cutoff | 034 | 148 |
| E4 · Until settlement | 035 | 149 |

A tick is relative to T0 = 1800000000. The balance array is [client, provider, Core]. Status 2 means Submitted, 3 Completed, 4 Rejected and 5 Expired. In the main series an observer activates the backup at 79. Both E4 and G4 receive a vote at 90 and attempt settlement at 100. E4 uses YES and G4 uses NO. A read at 100 follows the attempt, then a separate caller attempts claimRefund at 101, including on terminal jobs. The deadline is exclusive at 100. The two waiting policies use a five-tick window.

## Findings to compare

For each main run, 19 traces × 3 policies × 2 evaluator variants give 114 jobs and 654 recorded steps. The original 18 traces retain all 54 published operation/tick outcomes under each variant. Each of the 57 baseline jobs has a matching control job with identical event inputs. The two variants differ only in how the test evaluator applies the settlement deadline to a negative vote.

| Trace and policy | Both paths guarded | Only complete guarded |
|---|---|---|
| E4 · Immediate | Completed at 90 | Completed at 90 |
| E4 · Both waiting policies | Expired at 101 | Expired at 101 |
| G4 · Immediate | Rejected at 90 | Rejected at 90 |
| G4 · Both waiting policies | Expired at 101 | Rejected at 100 |

In the two differing pairs, inspect steps 2, 3 and 4 (zero-based). With both paths guarded, the evaluator refuses settlement at 100 with `EVAL: SETTLEMENT_CLOSED`. The Core still reports Submitted. The explicit claim succeeds at 101 and emits JobExpired. With only complete guarded, the Core emits JobRejected and returns 100 units to the client at 100. The claim at 101 reverts with `ACPCore: no escrowed funds to refund`. Both end with [100, 0, 0]. A comparison of final balances alone misses the difference in status and timing.

The follow-up contributes four separate jobs and 16 steps per run, all using the regular evaluator. K1 (kontrolle_000 and 001) omits the claim. The job still holds 100 units in Submitted at 101. K2 (002 and 003) calls reject directly from the relayer at 100. The Core refuses the caller with `ACPCore: only client or evaluator`. Neither control releases funds. Across both recorded runs the package contains 236 executions and 1,340 steps.

## Verify the archived evidence

From the extracted root, run either the checksum command or the read-only Python check. The latter also verifies the manifest. Python 3.10+ and its standard library suffice.

~~~sh
shasum -a 256 -c SHA256SUMS
python3 -I -B check.py
~~~

The checker reconstructs each JSONL from Forge's recorded file writes. It checks the input schedules, caller, clock, observed reverts, full getJob results, terminal events, balances, transfers and the two controls. It compares terminal outcomes with v0.4 and G4, checks the differences within paired step records, and requires byte-identical raw repeats. It does not execute Forge or establish the authenticity of the underlying archive. The expected outcomes and the checker's logic are available for inspection. No summary table is read as evidence of actual outcomes.

## Optional local repetition

Recorded versions are Forge 1.5.1-stable (b0a9dd9ceda36f63e2326ce530c10e6916f4b8a2) and native solc 0.8.24+commit.e11b9ed9. The projects use Shanghai and 200 optimizer runs, with via-IR and FFI disabled. Only local test tokens and deterministic roles are used. With both tools already installed, set SOLC_BIN to the absolute path of that compiler and run from the root of a fresh extraction. Use a new directory for each repetition.

~~~sh
set -eu
work="$(mktemp -d)"
for suite in main controls
do
  cp -R "$suite/project" "$work/$suite"
  (
    cd "$work/$suite"
    mkdir raw
    forge build --offline --use "$SOLC_BIN" --build-info
    forge test --offline --use "$SOLC_BIN" -vvvv > ../"$suite".log 2>&1
  )
  diff -r "$suite/run-1/raw" "$work/$suite/raw"
done
printf 'Local copy and logs: %s\n' "$work"
~~~

The commands above are a suggested local repeat of the frozen tests. They have not been executed as part of packaging. Check any differences against the raw step records. Build paths, test durations and other host-specific metadata may vary.

## Provenance and limits

The Core comes from [ThoughtProof/erc8183-reference at cfd801d9](https://github.com/ThoughtProof/erc8183-reference/tree/cfd801d93d3f83d197ad4e8105709dcf03d92fb4). OpenZeppelin sources are pinned to 5fd1781b1454fd1ef8e722282f86f9293cacf256. Both projects contain the original ACPCore.sol with SHA-256 `e9d077e112addd07c1adab8807c9541399cfb459e9790e37c87b7ee8da7b977d`.

The two project trees, raw files, Forge test logs, build stdout and stderr, tool versions and exit-code files are unchanged copies. Each build-summary.json was derived from the corresponding original build information and artifacts. The hashes of deployedBytecode.object refer to compiler templates before constructor-specific immutable values are applied. The review copy omits machine paths, full build metadata and the original automation scripts. The original main archive's outer manifest omitted the nested input manifest. That file matched both the archived freeze list and the pinned assignment. This review has its own complete file manifest.

| Source ZIP | SHA-256 |
|---|---|
| Original assignment | `5aba547ad5e814b39edc03c46c4f2ac229dcd489d14a63a2bd4c20417b652184` |
| Main return | `c25bc657d07fc0a686733c6e3359250df6e9fd61022297c5d826b5ffc09ffe51` |
| Control return | `424f1ad3599a101da23e7fbbce0663f7fc6619180f749d618ff0cf3d3347799e` |

These observations apply to the pinned local evaluator and Core. The lab assumes authenticated inputs. It does not measure live inclusion, delivery quality or downstream reputation effects. Production HOLD remains in effect.
