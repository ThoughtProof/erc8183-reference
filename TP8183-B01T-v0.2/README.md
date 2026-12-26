# Backup evaluator timing · TP8183-B01T v0.2

**26 December 2026 · Offline discussion model for ERC-8183**

How late can a verified conflict change a backup evaluator’s decision? F1 and F2 test the earliest possible settlement. The backup says YES at tick 90. A contrary verdict and a settlement call both arrive at 95. If conflicts count until settlement, changing their order changes who gets paid. With a fixed cutoff at 95, both orders pay the provider.

The starting cases come from @babyblueviper1’s [proposal in #510](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/510). [ThoughtProof’s example in #511](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/511) and [the reply in #512](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/512) motivate the comparison. These are candidate policy choices. This package makes no claim about conformance or the behavior of a deployed contract.

Version 0.2 adds F1, F2 and a bundle verifier. The 13 earlier input traces, the simulation code, all 39 earlier outcomes and their intermediate steps are unchanged from v0.1.

## Reproduce the results

From the extracted folder, use Python 3.10 or later with its standard library. No installation, network connection or credentials are needed.

```sh
python3 -I -B verify.py
```

A successful run prints PASS. The verifier checks the six file digests in `SHA256SUMS`, replays the 15 traces under all three policies, checks the 12 admission decisions and compares every step with `results.json`. It also checks that each run has one terminal outcome and that F1 and F2 differ only in event order.

To save a separate replay on macOS or Linux, run the following commands.

```sh
python3 -I -B replay.py > observed.json
cmp observed.json results.json
```

For an independent implementation, start with `vectors.json` and the rules below. Run each trace from a fresh state and append the shared `tail` in order. Compare against `expected.json` for terminal outcomes and admission decisions, then against `results.json` for the step history. The bundled verifier checks internal consistency. Agreement alone cannot establish that a policy is appropriate for a real job.

## Inputs and assumptions

- Each job starts in `Submitted`. The parties fix the backup, policy and deadlines at creation. The primary window ends at tick 80, exclusively. At 79, the last eligible logical tick, a verified primary conflict activates the designated backup.
- The backup is intended to assess the original deliverable against the precommitted criteria before seeing the primary verdicts. The simulation takes authenticated statements as inputs and cannot establish what the reviewer saw. Opposing statements refer to the same backup key, job, deliverable, criteria and decision slot. Receipt lifetimes cover the job.
- Time denotes recognition by the consumer. Process events at the same tick from left to right. These are logical ticks. No block production or transaction inclusion schedule is assumed.
- The first backup verdict is due by 90 inclusive. An opposing statement recognized later can still serve as conflict evidence. A repeat of the same verdict preserves the original acceptance time. Once voided, the backup cannot recover in this job.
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

D2 tests the gap after close. D3 and D4 hold the timestamp at 97 and swap transaction order. F1 and F2 move that pair to 95, so the gap is zero. Under `untilSettlement`, a conflict processed first still voids the backup. The later refund requires a claim. Under `window`, the same conflict is already too late. E4 separately checks the exclusive settlement boundary at expiry.

This model exercises timing for the supplied inputs only. It does not verify signatures, evaluate work quality, authenticate reviewers, simulate a chain, execute a contract or transfer tokens.
