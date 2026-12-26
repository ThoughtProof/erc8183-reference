# Backup evaluator timing · TP8183-B01T v0.3

**26 December 2026 · Offline discussion model for ERC-8183**

How late can a verified conflict change a backup evaluator’s decision? F1 and F2 test the earliest settlement tick under the two waiting policies for a first YES at 90. The backup says YES at tick 90. A contrary verdict and a settlement call both arrive at 95. If conflicts count until settlement, changing their order changes who gets paid. With a fixed cutoff at 95, both orders pay the provider.

The starting cases come from @babyblueviper1’s [proposal in #510](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/510). [ThoughtProof’s example in #511](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/511) and [the reply in #512](https://ethereum-magicians.org/t/erc-8183-agentic-commerce/27902/512) motivate the comparison. These policies are proposals for discussion. This package makes no claim about conformance or the behavior of a deployed contract.

## What changed

[@babyblueviper1’s independent implementation](https://github.com/babyblueviper1/invinoveritas/tree/d8f72119a15a4dc013d36cc8244ca2fb27488d58/examples/erc8183-backup-timing-20261226) reproduces the 45 published terminal outcomes from [ThoughtProof’s post](https://ethereum-magicians.org/t/27902/517). The author contributed G1 and G2 for two previously untested rules. The independent check did not cover the package execution, admission decisions, intermediate steps, signatures or a contract.

Version 0.3 adds G1 and G2 to the main set. G3 is a separate probe. It preserves all 15 original inputs, their 45 histories and the 12 admission results from [v0.2](https://github.com/ThoughtProof/erc8183-reference/tree/cbb7f5e49bc70cbdf6e8a57a187c333aed07846c/TP8183-B01T-v0.2). The two new traces test a late first response and a third verdict after a conflict.

- **G1.** In v0.2 a first YES at 91 triggered an assertion. The model now records `LATE_FIRST_IGNORED` and starts no clock. SETTLE at 97 finds `NO_VERDICT` in every mode. A claim at 101 completes the refund.
- **G2.** In v0.2 a third YES at 95 already left the backup disqualified in the two waiting modes. The model now makes this explicit with `VOID_NO_CHANGE`. It checks for `VOID` at 97. Under Immediate the job is already complete at 90.

## Reproduce the results

Download `TP8183-B01T-v0.3.zip` and `TP8183-B01T-v0.3.zip.sha256` from the same GitHub directory. To check the archive on macOS or Linux with `shasum`, run the following command in your download directory.

```sh
shasum -a 256 -c TP8183-B01T-v0.3.zip.sha256
```

Extract the ZIP and open the extracted folder. The scripts use Python 3.10 or later and its standard library. They run offline without credentials.

```sh
python3 -I -B verify.py
```

A successful run prints PASS. The verifier checks the seven file digests in `SHA256SUMS`, replays the 17 traces under all three policies, checks the 12 admission decisions and compares every step with `results.json`. It also checks that each run has one terminal outcome and that F1 and F2 differ only in event order. G1 and G2 have explicit checks for the intermediate states.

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

D2 tests the gap after close. D3 and D4 hold the timestamp at 97 and swap transaction order. F1 and F2 move that pair to 95, so the gap is zero. Under `untilSettlement`, a conflict processed first still voids the backup. The later refund requires a claim. Under `window`, the same conflict is already too late. E4 separately checks the exclusive settlement boundary at expiry.

## Optional probe · G3 proposal

ThoughtProof proposed this separate experiment after testing G2. It is excluded from the 17 main traces and the 51 terminal comparisons. Run it from the same folder after verification.

```sh
python3 -I -B probe.py
```

The probe runs the model and a deliberately faulty copy in temporary folders. In the faulty copy, a third verdict restores a voided backup and starts a fresh five-tick wait. The two versions agree on every terminal result in the main set. The full verifier also checks the intermediate states, which expose the fault in G2.

In G2, a restart at 95 moves the earliest possible settlement to 100. Settlement must occur strictly before 100. The call at 97 therefore reports WAIT instead of VOID, but both paths end in a refund at 101. A check limited to the final outcome would miss the restart.

For a consumer that only reports final outcomes, shift all three verdicts five ticks earlier and keep settlement at 97. This also puts the third statement within the first-response deadline. With the fault, the new wait ends at 95 and the call at 97 can pay the provider.

| G3 · YES@85 → NO@89 → YES@90 → SETTLE@97 | Immediate | Cutoff | Until settlement |
|---|---|---|---|
| Correct model | COMPLETE@85 | REFUND@101 | REFUND@101 |
| Faulty restart | COMPLETE@85 | COMPLETE@97 | COMPLETE@97 |

This model exercises timing for the supplied inputs only. It does not verify signatures, evaluate work quality, authenticate reviewers, simulate a chain, execute a contract or transfer tokens.
