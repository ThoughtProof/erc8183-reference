# Backup evaluator timing · TP8183-B01T v0.4

**26 December 2026 · Offline discussion model for ERC-8183**

G3 joins the main set. It tests whether a third verdict can improperly restore a disqualified backup and start a fresh waiting period. A verifier that only observes who received the funds and when can now detect this fault. The 18 timelines run under three policies, giving 54 terminal outcomes. Four alternative deadlines under the same three policies yield 12 separate admission checks.

## What changed

[ThoughtProof v0.3](https://github.com/ThoughtProof/erc8183-reference/tree/7af4aac65e276cbdf84b169911999cb090adc97e/TP8183-B01T-v0.3) used G3 in a separate probe. Version 0.4 includes it in `vectors.json`, `expected.json` and `results.json`. The simulation in `replay.py` is byte-identical to v0.3. The original 17 inputs, their 51 step histories and all 12 admission decisions are unchanged.

The starting cases came from [@babyblueviper1 in #510](https://ethereum-magicians.org/t/27902/510). [ThoughtProof’s example](https://ethereum-magicians.org/t/27902/511) and [the subsequent reply](https://ethereum-magicians.org/t/27902/512) motivated the comparison. [The first 15 traces](https://ethereum-magicians.org/t/27902/517) cover A1 through F2. @babyblueviper1 contributed G1 and G2. ThoughtProof proposed G3 in [#519](https://ethereum-magicians.org/t/27902/519).

The [independent check by @babyblueviper1](https://github.com/babyblueviper1/invinoveritas/tree/f16034baead1a3b4fcb908f3062d194035070a3c/examples/erc8183-backup-timing-20261226) includes G3 and three deliberately faulty variants. For v0.4, we compared both implementations on the same 18 timelines. All 54 regular terminal outcomes and all 162 terminal outcomes across the three faulty variants agreed. This compares event inputs and terminal results only. Intermediate steps and deadline admission decisions are checked locally. The two bundled commands below run the local tests. The comparison with the linked implementation was a separate check.

## Reproduce the results

Download `TP8183-B01T-v0.4.zip` and `TP8183-B01T-v0.4.zip.sha256` from the same directory. To check the ZIP before extracting it on macOS or Linux with `shasum`, run the following command in the download directory.

```sh
shasum -a 256 -c TP8183-B01T-v0.4.zip.sha256
```

Extract the ZIP and run both commands from the extracted directory using Python 3.10 or later. They run offline with the standard library.

```sh
python3 -I -B verify.py
python3 -I -B probe.py
```

The verifier checks all seven file digests in `SHA256SUMS`, replays 54 cases and verifies the 12 admission checks. It compares the full step history with `results.json` and checks the order-sensitive F1/F2 pair and the intermediate states of G1 through G3. The probe changes one rule at a time on temporary copies. It fails if the exact set of changed outcomes or the specified settlement states differ from the predictions below.

To save a separate replay on macOS or Linux, run the following commands.

```sh
python3 -I -B replay.py > observed.json
cmp observed.json results.json
```

For an independent implementation, start with `vectors.json` and the rules below. Run each trace from a fresh state and append the shared `tail` in order. Compare against `expected.json` for terminal outcomes and admission decisions, then against `results.json` for the step history. The bundled verifier checks internal consistency. Agreement alone cannot establish that a policy is appropriate for a real job.

## How the two implementations were compared

We matched the event sequences and compared the final operation and tick for each trace and policy. The independent script uses Y, N and S for YES, NO and SETTLE, with common activation at 79 and a refund claim at 101. Its policy names `immediate`, `cutoff` and `until` correspond to `immediate`, `window` and `untilSettlement` here.

| Local model in `probe.py` | Arguments to the linked script’s `outcome` function | Matching terminal outcomes |
|---|---|---|
| correct | Defaults | 54/54 |
| late | `due=10**9` | 54/54 |
| clear | `void_is_final=False` | 54/54 |
| restart | `restart=True` | 54/54 |

Each fault was introduced in isolation. Agreement on a faulty run means both implementations produced the same result under that fault. The final section shows which results differed from the correct model.

## Inputs and assumptions

- Each job starts in `Submitted`. The parties fix the backup, policy and deadlines at creation. The primary window ends at tick 80, exclusively. At 79, the last eligible logical tick, a verified primary conflict activates the designated backup.
- The backup is intended to assess the original deliverable against the precommitted criteria before seeing the primary verdicts. The simulation takes authenticated statements as inputs and cannot establish what the reviewer saw. Opposing statements refer to the same backup key, job, deliverable, criteria and decision slot. Receipt lifetimes cover the job.
- Time denotes recognition by the consumer. Process events at the same tick from left to right. These are logical ticks. No block production or transaction inclusion schedule is assumed.
- The first backup verdict is due by 90 inclusive. A first YES or NO recognized after 90 but before expiry is ignored. If a first verdict was accepted on time, a later opposing statement can still serve as conflict evidence under the chosen policy. A repeat of the same verdict preserves the original acceptance time. Once voided, the backup cannot recover in this job.
- YES allows the evaluator to complete the job. NO allows the evaluator to reject it. A rejection records an explicit decision. A silent or disqualified backup leaves the job open for a possible timeout refund.
- Both completion and rejection require `t < expiredAt`. In this example the settlement deadline and refund threshold coincide at 100. At 100 the expiry check only records eligibility. A separate claim at 101 refunds any open job. Without a claim, eligibility alone moves no funds. Terminal outcomes are final.

## Policy fixed at creation

| Policy | First verdict | Effect of a verified conflict |
|---|---|---|
| Immediate · `immediate` | Settles in the same step, W = 0. | Later evidence cannot change the outcome. |
| Cutoff · `window` | Wait W = 5 ticks. A separate settlement call can succeed at or after close. | Voids the backup only if recognized strictly before first acceptance + W. Evidence at close or later cannot stop settlement. |
| Until settlement · `untilSettlement` | The same five-tick wait and separate call apply. | Voids the backup if processed before settlement commits, including at or after close. |

All examples meet the proposed strict admission rule `expiredAt > 80 + 10 + W + 2`. The final two ticks reserve time for inclusion without adding a mandatory wait. Four alternative deadlines test admission independently under each policy.

| Candidate expiry | Immediate | Cutoff | Until settlement |
|---|---|---|---|
| 92 | No | No | No |
| 93 | Yes | No | No |
| 97 | Yes | No | No |
| 98 | Yes | Yes | Yes |

## Traces and terminal outcomes

Each row omits the common activation at 79, eligibility check at 100 and claim at 101. SETTLE is an attempt. The outcome column gives the operation that actually commits and its tick.

| ID | Events | Immediate | Cutoff | Until settlement |
|---|---|---|---|---|
| A1 | YES@90 → SETTLE@97 | COMPLETE@90 | COMPLETE@97 | COMPLETE@97 |
| B1 | YES@90 → NO@94 → SETTLE@97 | COMPLETE@90 | REFUND@101 | REFUND@101 |
| B2 | NO@90 → YES@94 → SETTLE@97 | REJECT@90 | REFUND@101 | REFUND@101 |
| C1 | SETTLE@97 | REFUND@101 | REFUND@101 | REFUND@101 |
| D1 | YES@90 → NO@95 → SETTLE@97 | COMPLETE@90 | COMPLETE@97 | REFUND@101 |
| D2 | YES@90 → NO@96 → SETTLE@97 | COMPLETE@90 | COMPLETE@97 | REFUND@101 |
| D3 | YES@90 → NO@97 → SETTLE@97 | COMPLETE@90 | COMPLETE@97 | REFUND@101 |
| D4 | YES@90 → SETTLE@97 → NO@97 | COMPLETE@90 | COMPLETE@97 | COMPLETE@97 |
| E1 | YES@90 → YES@94 → SETTLE@95 | COMPLETE@90 | COMPLETE@95 | COMPLETE@95 |
| E2 | NO@90 → SETTLE@97 | REJECT@90 | REJECT@97 | REJECT@97 |
| E3 | YES@90 → SETTLE@94 → SETTLE@95 | COMPLETE@90 | COMPLETE@95 | COMPLETE@95 |
| E4 | YES@90 → SETTLE@100 | COMPLETE@90 | REFUND@101 | REFUND@101 |
| E5 | NO@90 → NO@94 → SETTLE@95 | REJECT@90 | REJECT@95 | REJECT@95 |
| F1 | YES@90 → NO@95 → SETTLE@95 | COMPLETE@90 | COMPLETE@95 | REFUND@101 |
| F2 | YES@90 → SETTLE@95 → NO@95 | COMPLETE@90 | COMPLETE@95 | COMPLETE@95 |
| G1 | YES@91 → SETTLE@97 | REFUND@101 | REFUND@101 | REFUND@101 |
| G2 | YES@90 → NO@94 → YES@95 → SETTLE@97 | COMPLETE@90 | REFUND@101 | REFUND@101 |
| G3 | YES@85 → NO@89 → YES@90 → SETTLE@97 | COMPLETE@85 | REFUND@101 | REFUND@101 |

D2 tests the gap after close. D3 and D4 hold the timestamp at 97 and swap transaction order. F1 and F2 move that pair to 95, so the gap is zero. Under `untilSettlement`, a conflict processed first still voids the backup. The later refund requires a claim. Under `window`, the same conflict is already too late. E4 separately checks the exclusive settlement boundary at expiry.

## What the three fault tests reveal

Each row below changes one rule. A difference counts only if the terminal operation or its time changes. The count covers all 18 traces under all three policies.

| Fault | Cases that detect it | Changed terminal outcomes |
|---|---|---|
| Accept an initial verdict past the response deadline | G1 under all three policies | 3 of 54 |
| Allow the third verdict (YES) to clear a conflict and retain the original clock | G2 and G3 under both waiting policies | 4 of 54 |
| Allow the third verdict (YES) to clear a conflict and restart the clock | G3 under both waiting policies | 2 of 54 |

**Why keep both G2 and G3?** Under either waiting policy, the pair distinguishes the two recovery faults in this experiment. In G2 the third verdict (YES) arrives at 95. A new five-tick wait would reach the exclusive expiry at 100, so the attempt at 97 would still fail. G3 moves the three verdicts five ticks earlier while keeping the settlement attempt at 97. A faulty restart at 90 would then allow settlement from 95.

| Behavior in either waiting policy | G2 at 97 | G2 final | G3 at 97 | G3 final |
|---|---|---|---|---|
| Conflict remains final | VOID | REFUND@101 | VOID | REFUND@101 |
| Conflict cleared, original clock retained | COMPLETE | COMPLETE@97 | COMPLETE | COMPLETE@97 |
| Conflict cleared, clock restarted | WAIT | REFUND@101 | COMPLETE | COMPLETE@97 |

Under Immediate, the first YES has settled the job at 90 in G2 or 85 in G3. The later statements cannot affect those payments. G1 separately establishes that a late first verdict leaves no accepted verdict. The claim at 101 triggers the refund.

These are discussion vectors for a timing model. They cannot establish signature validity, the quality or independence of an assessment, transaction inclusion, ERC conformance or the behavior of a deployed contract. No tokens move.
