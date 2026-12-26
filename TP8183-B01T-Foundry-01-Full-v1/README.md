# TP8183-B01T · Foundry 01 · Full v1

[Download the full Foundry ZIP](TP8183-B01T-Foundry-01-Full-v1.zip) · [SHA-256 file](TP8183-B01T-Foundry-01-Full-v1.zip.sha256) · [Baseline matrix](comparison/matrix_18_baseline.md) · [E4 comparison](comparison/e4_comparison.md)

SHA-256 of the full ZIP is `e0100f267d5814d2c5812a10ff6b35ecb515beaddf29bdff17494da1e88efca5`.

**Publication check.** A clean extraction passed both manifests and the offline Python checks. All 256 shared evidence files match [Review-v2](../TP8183-B01T-Foundry-01-Review-v2/) byte for byte. A fresh EVM run on the packaging host was **NOT_RUN** because local Forge and solc were unavailable. Both original Forge logs are included. The instructions below apply to the extracted ZIP.

This offline package brings together the Foundry project, vendored Solidity dependencies, v0.4 vectors, runner, raw evidence from both original runs and comparison tables. The question is whether the lab evaluator enforces its settlement deadline when the core already permits a refund.

**Recorded result.** Each original Forge log reports 123 passed tests. All 54 baseline outcomes agree with the published operation and tick. Only the two E4 waiting-policy pairs change in the control. The raw records and canonical steps and admissions match byte for byte across runs.

**Scope.** The lab uses test tokens, a local evaluator and the pinned ThoughtProof fork's unmodified ACPCore. It assumes authenticated inputs. The results cover this composition only. They establish no claims about other implementations, signature verification, reviewer independence, block inclusion or the quality of a verdict. Production remains on hold. The original raw-data requirement is only partially met. See “Evidence limits” below.

## One-pass review

Start with `comparison/matrix_18_baseline.md` and `comparison/e4_comparison.md`. Compare the operation and tick for each trace under Immediate, Cutoff (`window`) and Until settlement. C means complete, R means reject and F means an explicit refund. Ticks count seconds from 1800000000. Each raw job identifies its plan entry and roles. The optional Review-v2 ZIP adds `outcomes.csv` and `read-index.csv` with file and log line numbers.

In E4 the positive verdict arrived at tick 90. The settlement attempt at tick 100 coincided with both the evaluator deadline and job expiry. Balances below are client / provider / escrow in test units.

| Waiting-policy observations | Cutoff job | Until settlement job | Tick 100 | Tick 101 | Balances |
|---|---|---|---|---|---|
| Baseline | 034 | 035 | Evaluator reverted with `EVAL: SETTLEMENT_CLOSED` | Explicit refund succeeded | 100 / 0 / 0 |
| Paired control | 088 | 089 | Core completed the job | Explicit refund reverted with `ACPCore: no escrowed funds to refund` | 0 / 100 / 0 |
| No refund caller | 108 | 109 | Evaluator refused settlement | Still Submitted | 0 / 0 / 100 |

Immediate had already settled at tick 90 in jobs 033 and 087. The wrong-caller control, job 110, stopped in the core with `ACPCore: only evaluator`. The test-only variant changed the evaluator's settlement deadline check. Each pair retained the same input sequence, actors and timing. The other 52 pairs had identical outcomes. In this composition, eligibility to claim a refund can coexist with the core's ability to accept an authorized completion until a terminal call succeeds.

Each original run covers 111 jobs with 637 steps, plus 12 admission checks (five accepted, seven refused). The 111 jobs comprise 54 baseline cases, 54 paired controls and three additional controls. The traces, exit codes, comparisons, raw records, revert bytes and balances are in `run-1/`, `run-2/` and `comparison/`.

## Verify the archive

Unzip into a new directory and enter the folder containing this README. Keep the directory clean, including hidden files. Save all output and any optional review ZIP outside it. The verifier requires Python 3.10+ with its standard library. Choose either of the following commands. The second also verifies the separately published Review-v2 ZIP placed beside this folder.

```sh
python3 -I -B verify-archive.py
```

```sh
python3 -I -B verify-archive.py --review ../TP8183-B01T-Foundry-01-Review-v2.zip
```

The checker verifies both manifests, pinned sources, all 30 frozen project files and 21 compiler inputs. It regenerates the test source, checks 123 names against each log, normalizes both raw directories in temporary storage and reruns the trace checks and original audit. It also regenerates and compares nine comparison files per run. The trace script checks selected E4 call markers. The auditor checks the normalized plan including 637 steps and 12 admissions. An archive check verifies recorded evidence only.

## Run a fresh local EVM replay

Use Bash, `shasum`, `cmp`, `diff`, a writable /tmp, Python 3.10+, Forge 1.5.1-stable (commit `b0a9dd9ceda36f63e2326ce530c10e6916f4b8a2`) and native solc 0.8.24 (`e11b9ed9`). Supply verified local tools for your platform. The runner requires no RPC, wallet, network download or fee. The original runs used macOS arm64. Their reported binary digests and build settings are in `freeze/toolchain.json`. Other platforms have different binaries. The wrapper checks reported versions and the Forge commit. It records local tool digests after a successful run.

With the required tools in PATH run this command from the package root.

```sh
bash ./replay-checked.sh
```

Alternatively set `FORGE_BIN`, `SOLC_BIN` and `PYTHON_BIN` to absolute executable paths before invoking the wrapper. It exits with code 10 if the required executables are missing or the Forge or solc version checks fail. Each invocation creates a new output directory under /tmp, prints its path and calls the original `run-offline.sh`. It checks the audit, compares both canonical streams against run 1 and regenerates the comparison directory. Run twice for two independent builds. Retain the output directories. Compare raw records when using the same toolchain. Log timings, diagnostic order and temporary paths may differ. The final `FRESH REPLAY PASS` message requires a successful local EVM run and comparison.

To rerun the original auditor on the archived streams alone, stay at the package root.

```sh
set -eu
python3 -I -B input/tools/audit.py "$PWD/run-1"
python3 -I -B input/tools/audit.py "$PWD/run-2"
```

## Evidence limits

- The harness saved 112 read summaries of 96 bytes in each run. They contain job status and expiry plus a timestamp from the harness. All 224 summaries agree with the decoded calls and recorded times. The full original ABI return bytes of `getJob` were never retained. The package preserves the original evidence without reconstruction. Replaying the unchanged harness also records summaries.
- The seven refused admissions in each Forge log display the label `new SafeERC20`. The test source calls the lab evaluator constructor. The revert data matches the expected refusals. The precise cause of the display discrepancy is unresolved. The zero address stored on failure is a placeholder and supplies no independent deployed-code check.
- The two archived Forge executions are the source of all reported measurements. Archive verification, a fresh execution and production readiness are separate matters.

## Provenance and integrity

This bundle preserves 354 files byte for byte from the original 359-file submission, including the runner, complete frozen project, toolchain record, measurements, test plan, reference and comparison outputs. The original ZIP had SHA-256 `27489c9615c9ba70312338d0a1dd86aa1bb25485786cb21d211ca11bd6b1e407`. The public edition omits the internal assignment and superseded German report, replaces this README and both manifests, and adds two verification helpers. The outer manifest includes the inner manifest and excludes only itself. The optional Review-v2 comparison checks the exact list of differences against its original inventory and all 256 shared evidence files directly.

| Item | Identity |
|---|---|
| Source fork and v0.4 vectors | [ThoughtProof/erc8183-reference at cfd801d9](https://github.com/ThoughtProof/erc8183-reference/tree/cfd801d93d3f83d197ad4e8105709dcf03d92fb4/TP8183-B01T-v0.4) |
| OpenZeppelin dependency | `5fd1781b1454fd1ef8e722282f86f9293cacf256` |
| v0.4 ZIP SHA-256 | `00cd200197816de748c22fe85841aab4f509a2e095415442cb4f237c26cacbd6` |
| ACPCore.sol SHA-256 | `e9d077e112addd07c1adab8807c9541399cfb459e9790e37c87b7ee8da7b977d` |
| steps.jsonl SHA-256 | `426bace08e92bd245b53053aa3cc60cfe2d47f66895373371bcea6b2b92d2add` |
| admission.jsonl SHA-256 | `aa0e11f956a942e5e49ec9228d8579911bc7275cc095f909075f6ac1b9167e90` |
| [Review-v2 ZIP](https://raw.githubusercontent.com/ThoughtProof/erc8183-reference/72e449b47722ee29bdda959740c72950575bb91b/TP8183-B01T-Foundry-01-Review-v2/TP8183-B01T-Foundry-01-Review-v2.zip) SHA-256 | `95f42bc2ad8a6316a0ecd5af61477b6eccb45f7249c2ccac114c24d66b233f3d` |

Thanks to @babyblueviper1 for G1, G2, the E4 negative control, explicit refund calls and the request to record revert reasons. ThoughtProof contributed G3. Original vendor licenses accompany the sources.
