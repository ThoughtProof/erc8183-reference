# Can one backup evaluator restore its own authority?

**ThoughtProof · ERC-8183 timing experiment · Foundry-03 · 27 December 2026**

In G5 and G6 the same backup evaluator contradicts its first vote, then repeats the second vote. Under both waiting policies the baseline keeps the conflict in force. A settlement attempt at tick 97 fails with `EVAL: VOID`. All 100 units remain in escrow at 100. A separate caller claims them for the client at 101.

This is a local experiment with a test token. Every vote concerns the same job, actor, criteria and deliverable. The lab assumes authenticated inputs. It does not test signatures, independent votes, authorized revisions or delivery quality. M1–M5 are deliberately altered lab evaluators. The observations concern these six implementations only. No production deployment is implied.

## Read the records first

Each run holds 432 jobs and 2,664 steps. Each job has a fresh setup, a 100-unit escrow and one terminal transition. In `run-1/ARM/raw/job_NNN.jsonl` and `run-2/ARM/raw/job_NNN.jsonl`, read the metadata and find the first step leaving Submitted (2). The terminal status gives Completed (3), Rejected (4) or Expired (5). Check the Core event, reason, token transfer and tick. The balance order is client, provider, Core. Every arm also includes the full Forge test trace.

| Check | Baseline IDs | Control IDs | What to compare |
|---|---|---|---|
| G5 | 172 / 173 | M1 244 / 245 | Same 100 to the client, different recorded status and tick |
| G6 | 175 / 176 | M2 319 / 320 | Client refund versus provider payment |
| G2 | 049 / 050 | M4 451 / 452 | Same terminal event, different reason for refusing settlement |
| K4 | 181 / 182 | M3 397 / 398 and M5 541 / 542 | Last message versus counted majority |
| K5 | 184 / 185 | M3 400 / 401 and M5 544 / 545 | Opposite direction |

IDs in each pair follow Cutoff (`window`) and Until settlement (`untilSettlement`). The preceding number is Immediate. The initial conflict activates the backup at 79. Its first vote is due by 90 inclusive. Both waiting policies require five ticks. Cutoff counts a conflict before that wait ends. Until settlement counts it up to successful settlement. Once recorded, the conflict remains binding in the baseline. Settlement closes at 100 in every arm. Tick 100 includes a read, and tick 101 includes an explicit refund attempt in every job.

## The two new traces

Y and N mean a Yes or No message from the same backup. S means a settlement attempt. C, R and F identify completion, rejection and a successful expiry refund. The suffix is the terminal tick.

| Trace | Messages | Immediate, all arms | Baseline under either waiting policy |
|---|---|---|---|
| G5 | Y85 → N89 → N90 → S97 | C85 | F101 |
| G6 | N85 → Y89 → Y90 → S97 | R85 | F101 |

At 89 the waiting baseline emits VoidBackup (4). At 90 it returns and emits VoidNoChange (5). The original vote and its acceptance time stay in place. Immediate has already settled at 85 when the other messages arrive.

## Which differences are observable?

The table holds for each waiting policy separately, in both recordings. The final column shows the stored acceptance tick relative to the job clock origin for K4 and K5.

| Evaluator after conflict | G2 | G5 | G6 | K4 | K5 | K4 and K5 acceptance tick |
|---|---|---|---|---|---|---|
| Baseline · stays void | F101 | F101 | F101 | F101 | F101 | 85 |
| M1 · restores No after initial Yes | F101 | R97 | F101 | R97 | F101 | 85 |
| M2 · restores Yes after initial No | F101 | F101 | C97 | F101 | C97 | 85 |
| M3 · restores latest vote | C97 | R97 | C97 | R97 | C97 | 85 |
| M4 · restores latest vote and restarts wait | F101 | R97 | C97 | R97 | C97 | 90 |
| M5 · counts one actor’s messages as votes | C97 | R97 | C97 | C97 | R97 | 85 |

- G2 uses Y90, N94, Y95, S97. M4 restarts the wait at 95. Its refusal at 97 says `EVAL: WAIT`, while the baseline records `EVAL: VOID`. Both finish at F101.
- K4 adds Y86 and Y87 to G5. K5 adds N86 and N87 to G6. M3 and M5 match on every main trace, including G5/G6. K4 and K5 reverse which direction wins under each rule.
- Across the 360 matched control comparisons per run, 26 differ in final balances, 48 in terminal operation or tick and 50 in observed steps. The extra 22 terminal changes are expiry refunds replaced by rejections. G2/M4 accounts for the two further step differences.

**Additional analysis after collection.** The previous 19 traces flag three of the five controls. The 21 main traces flag all five, but M3 and M5 still look alike. For each waiting policy, an exhaustive subset search over the 24 traces finds that G2, K4 and K5 separate all six implementations using terminal outcomes alone. No pair does. If final `acceptedAt` is also available, K4 and K5 suffice. These are examples of minimal subsets for this fixed panel. They do not replace the regression suite.

## Verify the copy offline

Use a fresh extraction. From this directory run the following command with Python 3.10 or later. No third-party packages are needed.

```sh
python3 -I -B check.py
```

The check verifies the inventory and project hashes, reconstructs outcomes from records, compares the two runs, checks the logged Core calls and bookkeeping, searches the case subsets and compares observations with the original reference table. It also checks the recorded Forge calls and reconstructs the JSONL bytes from the logged writes. The parsers target these archived Forge 1.5.1 logs. A match establishes internal consistency. Independent execution and authentication of the original recording remain separate questions.

- `plan/inputs.json` contains all 432 jobs. `reference/expected.csv` is the frozen pre-run table. The comparison uses the first actual terminal transition.
- `projects/` contains the six compiled source trees, including configuration, dependencies and licences, once each. The two recorded sets of sources match byte for byte. `plan/projects.sha256` pins all 149 project files.
- Each `run-N/` contains the original JSONL, Forge test and build logs, commands, exit codes, raw hashes and version record. This review copy omits machine-specific compiler work paths, build-info, internal correspondence and the private return report.
- The recorded versions are Forge 1.5.1-stable, solc 0.8.24 and Python 3.14.3. To reproduce a suite on a machine with these tools, copy its project into an empty working directory, create an empty `raw` subdirectory and use the recorded offline build and test commands with the local compiler path. Keep the review copy untouched. A green test line alone only confirms that the job ran.

Federico (@babyblueviper1) contributed G1, G2 and G4. ThoughtProof contributed G3, G5/G6 and the diagnostic cases. The [archived G4 comparison](https://github.com/ThoughtProof/erc8183-reference/tree/93a9dec6afc26209e76af34bd8e9250e2ef47a78/TP8183-B01T-Foundry-02-G4-Review) covers the earlier 19 traces. All 57 baseline records in that set match both current runs byte for byte. This historical comparison used the separate G4 archive.

| Source | SHA-256 |
|---|---|
| G4 review ZIP | `d6cf7703bf06e3207f94a3bf64ccbfbb5fb608d881081d2323d493fc05d6fa27` |
| Pre-run input ZIP | `60bda32a806abea17c2031ace0562097da8abfab2bb90d811a2bb9d21fff7170` |
| Original return ZIP | `675fb8592fe4cc7b96ab9bed83376c1f7cd2f985055d45b35d2cb53f8b5939a8` |
| Unchanged ACPCore.sol | `e9d077e112addd07c1adab8807c9541399cfb459e9790e37c87b7ee8da7b977d` |
