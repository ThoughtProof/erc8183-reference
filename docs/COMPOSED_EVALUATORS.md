# How Evaluator Products Compose at the Consumer Boundary

_Co-authored by: ThoughtProof, AHM (pablocactus)_
_For: ERC-8183 reference implementation_
_Status: Draft — all sections contributed; under review_

---

## 1. The Problem Composed Evaluation Solves

Single-evaluator settlement is brittle. Two failure modes:

1. **Behavioral trust without reasoning quality** — agent passes a reputation check but produces flawed reasoning (AHM says trustworthy, output is wrong)
2. **Reasoning quality without behavioral context** — agent produces correct reasoning but has no track record, or has been flagged elsewhere (output is right, agent is suspicious)

Composed evaluation solves both by combining **upstream behavioral signals** (AHM/AHS) with **downstream reasoning verification** (ThoughtProof PoT/RV) into a single binary settlement primitive.

**Key constraint:** The binary primitive (`ALLOW / BLOCK`) stays untouched. Composition happens *before* the binary output — the consumer sees one answer.

---

## 2. Evaluator Product Stacks

### 2.1 ThoughtProof: Reasoning Verification

```
Agent Loop
  │
  ├── Sentinel ($0.003–$0.005)     Pre-execution checkpoint
  │     "Should this action execute?"
  │
  ├── RV ($0.008–$0.08)           Single-decision adversarial verification
  │     "Is this reasoning defensible?"
  │     → Settlement verifier in composed evaluation
  │
  └── PLV ($0.04–$0.08)           Post-inference cascade audit
        "Did the output faithfully follow the plan/evidence?"
        → Optional audit upgrade for compliance/dispute
```

**For ERC-8183 settlement:** RV is the default binary verifier. PLV is the evidence-upgrade path when auditability is required.

### 2.2 AHM: Behavioral Diagnostics

```
Agent Wallet
  │
  ├── D1: Wallet Hygiene (weight 0.30 in 2D / 0.25 in 3D)
  │     Structural signals from on-chain transaction history
  │     "Is this wallet behaviourally well-formed?"
  │
  ├── D2: Behavioural Patterns (weight 0.70 in 2D / 0.45 in 3D)
  │     Variance and pattern signals from token-transfer activity
  │     "Does this wallet act consistently?"
  │
  ├── D3: Infrastructure Health (weight 0.30 in 3D, opt-in)
  │     Synchronous HTTP probe of agent service endpoint
  │     "Is the agent's operational surface reachable and well-formed?"
  │
  └── AHM Verify (separate product — post-transaction)
        6-role Claude-only adjudication pipeline
        "Did the agent deliver what it was paid to do?"
        → Standalone post-tx surface; does NOT compose into AHS
```

**Composite Agent Health Score (AHS):** 0–100, grade-banded A–F, with confidence enum (HIGH / MEDIUM / LOW / INSUFFICIENT). 2D mode (D1+D2) runs when no agent service endpoint is registered; 3D mode adds D3 when it is. EMA temporal smoothing (α=0.6) across the agent's scan history produces the final score.

**Confidence is computed independently of score.** Agents with sparse observation history receive INSUFFICIENT-confidence attestations alongside their composite score, rather than having sparseness penalise the score itself. This encodes the methodological principle that *limited evidence does not equal adverse evidence* — a sparse-history agent is unknown, not adverse, and downstream consumers handle the distinction under their own thresholds.

**For ERC-8183 settlement:** AHS is the upstream behavioural signal — the answer to "is this agent trustworthy to settle with?" before the binary verdict. AHM Verify is a separate post-transaction product that evaluates output correctness and does not feed into AHS; it operates as a distinct evaluator surface at a different lifecycle point.

---

## 3. Composition Architecture

### Layer model

```
┌─────────────────────────────────────────────────────────┐
│  Layer 3: ERC-8183 Job Lifecycle                        │
│  AgentJobManager (create → fund → submit → evaluate)    │
├─────────────────────────────────────────────────────────┤
│  Layer 2: Conditional Settlement                         │
│  verifier = composed evaluator (AHM + ThoughtProof)      │
├─────────────────────────────────────────────────────────┤
│  Layer 1: Dual Evaluator Composition                     │
│                                                          │
│  AHM (pablocactus)          ThoughtProof PoT/RV          │
│  Behavioral assessment      Reasoning verification       │
│  AHS Score 0–100            Binary: ALLOW / BLOCK        │
│  Confidence band            (+PLV if audit required)     │
│  "Is agent trustworthy?"    "Is output correct?"         │
│           ↓                         ↓                    │
│        COMPOSE → binary primitive (ALLOW / BLOCK)        │
└─────────────────────────────────────────────────────────┘
```

### Composition rule

```
IF PoT.verdict == ALLOW AND NOT (AHM.grade IN {D,E,F} AND AHM.confidence == HIGH)
  → APPROVE (settle)

IF PoT.verdict == ALLOW AND AHM.grade IN {D,E,F} AND AHM.confidence == HIGH
  → REJECT (AHM domain-veto: strong evidence of adverse behavior)

IF PoT.verdict == BLOCK
  → REJECT (see rationale below)

IF PoT.verdict == UNCERTAIN
  → defer to AHM.score threshold (score < 30 = reject, else = settle)
```

#### Why BLOCK is non-negotiable

A PoT BLOCK means the **reasoning itself is flawed** — the output contradicts the evidence, contains logical errors, or fails adversarial critique. No amount of behavioral trust compensates for a wrong answer. An agent with a perfect AHS trust score that produces provably flawed reasoning should not settle.

This is not PoT "overriding" AHM — it is domain separation enforced consistently. AHM answers "is this agent generally trustworthy?" PoT answers "is this specific output correct?" A trustworthy agent can still produce bad output. When it does, the output should not settle. AHM's trust score remains intact for the agent's next job.

The inverse also holds: PoT ALLOW does not override an AHM Grade D-F at HIGH confidence. If an agent has strong evidence of adverse behavior, a correct output does not make the agent trustworthy. The key distinction: limited evidence (LOW/INSUFFICIENT confidence) is not the same as adverse evidence — a low-confidence D grade means "not enough data to trust yet," not "proven bad actor."

**Principle: each evaluator has veto power in its own domain. Neither has override power in the other's domain.**

### Failure mode matrix

| PoT State | AHM State | Result | Rationale |
|---|---|---|---|
| ALLOW | Grade A-C (any confidence) | ✅ APPROVE | Happy path |
| ALLOW | Grade D-F at HIGH confidence | ❌ REJECT | AHM veto — strong evidence of adverse behavior |
| ALLOW | Grade D-F at LOW/INSUFFICIENT confidence | ✅ APPROVE with flag | Limited evidence ≠ adverse evidence; flag for audit |
| ALLOW | UNAVAILABLE/TIMEOUT | ⚠️ APPROVE with flag | Degrade gracefully; PoT passed, AHM absence ≠ adverse signal |
| BLOCK | any | ❌ REJECT | Reasoning failed — domain veto |
| UNCERTAIN | score ≥ 30 | ✅ APPROVE | AHM tiebreaker — sufficient trust |
| UNCERTAIN | score < 30 | ❌ REJECT | AHM tiebreaker — insufficient trust |
| UNCERTAIN | UNAVAILABLE/TIMEOUT | ❌ REJECT | No tiebreaker available — fail closed |
| TIMEOUT/ERROR | any | ❌ REJECT | Verification incomplete — fail closed |
| any | ERROR (malformed) | treat as UNAVAILABLE | Don't let malformed data influence settlement |

**Design principle:** Fail closed on verification failures. Degrade gracefully (with audit flag) only when the absent signal would not have changed the outcome anyway (PoT already ALLOW, AHM merely absent rather than adverse).

### AHM AHS as hybrid off-chain scoring input (ERC-8210 evidence payload integration)

ERC-8210 (Agent Assurance Protocol) v1 carries composition concepts — upstream references, slash record references, off-chain scoring — through the existing `bytes calldata evidence` parameter on `fileClaim()`, rather than through interface extensions. AAP v2's forthcoming IRiskHook surface (referenced separately in the AAP roadmap) is a distinct extension point. AHM's AHS integrates at the v1 evidence-payload layer, contributing the "dimensional scoring + shared reasoningCID" pattern demonstrated in [PR #1653](https://github.com/ethereum/ERCs/pull/1653) Scenario 3 (cmayorga, April 2026).

**The integration shape:**

```
Agent commits assurance via commitToJob()
  │
  ▼
Job runs under ERC-8183 lifecycle
  │
  ▼
Failure occurs (rejection, expiry, settlement default)
  │
  ▼
Claim filed via fileClaim(assuranceId, requestedAmount, evidence)
  │
  └── evidence payload contains:
        - reasoningCID → AHS-grounded scoring artefact
        - upstream references → multi-hop dependency context
        - slash record references → if applicable
```

**What AHS contributes:**

The `reasoningCID` points to an attestation that includes AHM's behavioural scoring (D-dimensional analysis, confidence enum, observation density) as part of the off-chain reasoning supporting the claim. The Beneficiary attaches this CID to `fileClaim()`; the AAP resolver reads it during claim adjudication. AHM produces the attestation; AHM does not adjudicate.

**What this surface does NOT do:**

- AHM does not gate `commitToJob()`. Collateral commitment remains within the agent's own decision (or the agent's funder's decision, if delegated funding extensions are used).
- AHM does not extend the `IAAP` interface. The v1 spec explicitly chose evidence-payload composition over interface extension.
- AHM does not adjudicate claims. Resolution is governed by AAP's claim lifecycle and its designated resolvers.
- AHM's roadmap focus is the v1 evidence-payload layer; the AAP v2 IRiskHook extension is a distinct surface, with separate work in progress by other contributors (per JackyWang's April 8 2026 thread post).

**Composition with §3's settlement rule:**

The same evidence — the `reasoningCID` referencing AHM's AHS attestation — can also surface in the §3 composition decision at the ERC-8183 settlement layer. AHS contributes to both the settlement composition (is this agent trustworthy to settle with?) and the claim filing process (was this agent's failure attributable to behaviour AHS would have flagged?). This is the cross-layer composition pattern: the same AHS attestation lands on both surfaces under different consumer questions, without either surface needing to know about the other's composition logic.

**Reference:** ERC-8210 (Agent Assurance Protocol), Ethereum Magicians forum thread, [PR #1653](https://github.com/ethereum/ERCs/pull/1653) (`ethereum/ERCs`), JackyWang attribution clarification April 8 2026.

---

## 4. ThoughtProof Verification Layer Details

### 4.1 RV as Settlement Verifier (default)

- **Input:** claim + rationale + evidence/context (from provider's deliverable)
- **Pipeline:** 3–4 independent evaluators → red-team critic → synthesizer → ALLOW/BLOCK/UNCERTAIN
- **Cost:** $0.008–$0.08 per verification
- **Attestation:** EdDSA-signed verdict (JWKS at `api.thoughtproof.ai/.well-known/jwks.json`)
- **Settlement fit:** Binary verdict maps to the evaluator's `complete()`/`reject()` call

### 4.2 PLV as Audit Upgrade (opt-in)

When the job requires compliance-grade evidence:

- **Input:** question/goal + plan_steps + trace/final action
- **Pipeline:** Cascade evaluation (multi-model, not adversarial)
- **Cost:** $0.04–$0.08 per verification
- **Attestation:** EAS on-chain (Base mainnet), opt-in via `issue_attestation: true`
- **Settlement fit:** EAS attestation anchors the full evidence trail; `reasonHash = keccak256(arweave_content)` when archival is used

### 4.3 Settlement payload semantics

```json
{
  "schema_version": "v1",
  "pot_verdict": "ALLOW",
  "ahm_score": 58,
  "ahm_confidence_band": "LOW",
  "composition_rule": "PoT_ALLOW + no_high_adverse_AHM",
  "plv_used": false,
  "evidence_ref": null
}
```

When PLV audit-upgrade is used:
```json
{
  "schema_version": "v1",
  "pot_verdict": "ALLOW",
  "plv_used": true,
  "plv_confidence": 0.89,
  "plv_arweave_id": "ar://abc123...",
  "composition_rule": "PoT_ALLOW + PLV_audit_upgrade"
}
```

---

## 5. Reproducibility Data

### Composed vs single-evaluator stability

| Metric | Single-evaluator (best model solo) | Composed (cascade + adversarial) |
|---|---|---|
| Pairwise oscillation | 8–12% (model-dependent) | 3.3% on cascade default |
| BLOCK→ALLOW flips | present in solo runs | 0 in scoped internal runs* |
| Verdict stability across n=3 | variable by model | consistent (12 tier×run combos, 120 cases each) |

*Dataset/date-specific observation, not a universal guarantee. The 0-flip result was observed on the current default cascade tier across the standard benchmark set. Different datasets or edge-case distributions may produce different results.

### Why composition reduces oscillation

Single-evaluator oscillation happens because one model's confidence boundary is noisy — the same input can land on either side of the threshold between runs. Composition reduces this through two mechanisms:

1. **Cascade escalation** — uncertain first-stage verdicts escalate to a second model rather than flipping
2. **Adversarial cross-check** — the red-team critic catches false-consensus verdicts that a solo model would let through

The 3.3% residual oscillation in composed evaluation comes from genuine boundary cases where the claim is ambiguous — not from model noise.

### AHM AHS stabilisation across rescan cycles

AHM's scoring is not one-shot. Each agent is rescanned on a grade-calibrated cadence (A/B-grade subjects every 720 hours, C-grade every 336 hours, others every 168 hours), producing cumulative scoring history rather than point-in-time snapshots. AHS evolves as observation density accumulates, with EMA temporal smoothing (α=0.6) preserving signal continuity while allowing genuine behavioural shifts to surface.

#### Confidence band progression

Confidence is computed from observation density and dimensional consistency, independently of the score itself. The representative pattern below illustrates how confidence typically progresses as observation history accumulates; exact thresholds in production also depend on dimensional consistency, not observation count alone.

| Scan count | Representative pattern (illustrative) |
|---|---|
| 1–2 | INSUFFICIENT |
| 3–8 | LOW |
| 9–50 | MEDIUM to HIGH (mid-density regime) |
| 50+ | HIGH (high-density regime, original calibration) |

The mid-density regime (roughly 10–50 observations) sits between AHM's original high-volume calibration and the sparse cold-start regime. Threshold mapping in this regime is acknowledged as an open methodology question — current behaviour assigns HIGH confidence based on dimensional consistency once observation density passes the boundary, but the threshold itself was calibrated against the high-volume regime and has not been recalibrated for mid-density behaviour. This is the surviving methodology question carried into the ERC-8183 case-library record (Case 4, Job #4 worked example).

#### Worked observation: Jeff CEO (ACP agent #2624)

Over 49 days and 146 transactions, AHM produced 10 cumulative scans. The behavioural pattern was mid-range stable: AHS 57 / Grade D / HIGH confidence in 9 of the 10 scans, with one transient observation at AHS 64 / Grade C on 2026-04-15 driven by a D2 dimensional spike (51 → 62 from a token-transfer activity burst). The D2 spike subsided in the following cycle and the agent returned to its baseline grade. EMA smoothing kept the composite stable across the transient — the temporal-smoothing pathway absorbed the single-cycle deviation without producing a false grade shift.

#### Stabilisation as composition value

For composed settlement, AHM's stabilisation matters because the composition rule in §3 relies on confidence-aware grade interpretation. A Grade D-F at HIGH confidence triggers the AHM domain veto (strong evidence of adverse behaviour). A Grade D-F at LOW or INSUFFICIENT confidence does not — the composer treats it as approve-with-flag. This distinction is only meaningful if the confidence enum is itself trustworthy, which requires stabilisation patterns of the kind documented above.

**Open question:** *Confidence calibration in the mid-density regime is the next methodology axis to address. AHM has not yet recalibrated the threshold mapping for n=10–50 observation density against modern observed-stability data, and the high-density calibration may be too aggressive in the mid-density regime. This is the surviving methodology question carried into the Case 4 case-library record and remains a live AHM workstream.*

---

## 6. On-chain Settlement Mapping

The existing ASP `AgentJobManager` settlement maps as follows:

| Settlement Primitive | ASP/Composed Equivalent |
|---|---|
| Job budget | `fund()` amount (e.g. 5 USDC) |
| Verifier | Composed evaluator (AHM + ThoughtProof) |
| Settlement proof | `reasonHash` in `complete()` call |
| Proof type | EdDSA verdict (RV) or EAS attestation UID (PLV) |
| Approve | `complete(jobId, reasonHash)` |
| Reject | `reject(jobId, reasonHash)` or deadline expiry |

The composed evaluation produces a single `reasonHash` that anchors the full composition trace. With the `commitmentHash` resolution from the §B.x discussion (#294–#303), this maps to `job.reason` as a `bytes32` commitment the consumer can verify in one call.

---

## 7. ERC-8004 Integration Shape

ThoughtProof attestations (EdDSA for RV, EAS for PLV/Sentinel) serve as **validation-registry payloads** posted against ERC-8004 Agent IDs:

- Agent IDs in the Identity Registry reference ThoughtProof verification as their quality-assertion source
- The attestation format (EdDSA JWT or EAS proof) becomes the on-chain evidence anchor
- Substrate-agnostic: works on any EVM chain where the ERC-8004 registry is deployed

This connects verification-at-execution with reputation-over-time — the composed evaluation from Section 3 produces attestations that feed back into the agent's on-chain reputation.

---

## 8. Worked Example

A full worked example of co-evaluator composition — Job #4 / Cycle 4, paired AHM × ThoughtProof attestations against ACP agent #2624 ("Jeff CEO"), with on-chain settlement, Arweave-anchored epistemic blocks, and the composition rule applied — is documented as Case 4 in the ERC-8183 Envelope-in-Action case library:

[envelope-in-action/cases/04-ahm-thoughtproof-cycle4.md](https://github.com/erc-8183-cases/envelope-in-action/blob/main/cases/04-ahm-thoughtproof-cycle4.md)

Case 4 covers: each evaluator's inner narrative (§8.1 AHM, §8.2 ThoughtProof), the composition rule applied to the paired jobs, the consolidated on-chain settlement table, and the uncoordinated convergence observation between the two independent evaluators.

---

## 9. Trade-offs and When Single Evaluation Suffices

Composed evaluation is not free. Two evaluator calls per settlement cost more in dollars and milliseconds than one. The question is when that cost is justified.

### Cost and latency overhead

For a single ERC-8183 settlement, dual evaluation adds:
- One additional evaluator call: AHM Agent Health Score scoring is x402-gated on Base, with results delivered in 1–3 seconds
- One additional verification path that can fail, requiring graceful degradation logic (handled in §3's failure mode matrix)

For most production settlement contexts, the cost of running AHM scoring is proportionate to the value of avoiding bad-settlement risk. For very low-budget or very high-volume flows where per-call cost matters, AHM offers a price ladder of dimensional endpoints suited to different signal-resolution requirements.

### When AHM alone is sufficient

AHM alone is the right choice when the question is **wallet trust without reasoning quality concerns**. Examples:
- Custody decisions: should this wallet be allowed to hold protocol-managed funds?
- Routing decisions: which agent in a marketplace should receive a routed task?
- Risk-band assignment: what collateral multiplier should attach to this counterparty?

In these scenarios, the consumer cares about the agent's behavioural track record. Whether a specific output is reasoning-correct is either not yet relevant (custody, routing) or outside the consumer's evaluation surface.

### When ThoughtProof alone is sufficient

ThoughtProof alone is the right choice when the question is **output correctness without behavioural context concerns**. Examples:
- One-shot verification jobs: an agent submits a single deliverable for binary verification, with no continuing relationship
- High-stakes single decisions: the deliverable's correctness matters far more than the agent's history
- Anonymous-source verification: the agent's identity or track record is not part of the trust model

In these scenarios, AHM's behavioural diagnostics either add no signal (no history to score) or are explicitly out of scope (anonymous trust model).

### When composition is the right call

Composition is the right call when **both** failure modes are in scope: an agent passing a reputation check while producing flawed output, and an agent producing correct output despite an unreliable behavioural track record. This is the common case for:
- Recurring agent commerce relationships under ERC-8183
- High-value settlements where verification cost is negligible relative to budget
- Compliance contexts requiring both behavioural attestation and output-correctness evidence

### What composition is not

Composition is not a confidence multiplier. Two evaluators returning ALLOW does not mean the answer is more correct than one — it means the answer survives both relevant failure modes. The composition rule in §3 does not average or weight verdicts; it enforces domain veto. The value is in scope coverage, not in agreement.

Composition is also not redundancy. AHM and ThoughtProof answer different questions on different evidence surfaces. Removing either evaluator removes a scope, not a copy. The decision to compose is a decision about which failure modes are worth verifying — not a decision about how much verification is enough.

---

## What This Document Deliberately Does NOT Do

1. **Does not modify the binary primitive.** ALLOW/BLOCK stays binary. Composition is pre-output.
2. **Does not propose new on-chain contracts.** Maps to existing ASP primitives.
3. **Does not require both evaluators.** Single-evaluator settlement still works. Composition is additive.
