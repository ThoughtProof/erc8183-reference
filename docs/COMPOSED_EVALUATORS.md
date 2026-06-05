# How Evaluator Products Compose at the Consumer Boundary

_Co-authored by: ThoughtProof, AHM (pablocactus)_
_For: ERC-8183 reference implementation_
_Status: Draft — ThoughtProof sections complete, AHM sections pending_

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

<!-- TODO (pablocactus): AHS scoring methodology
   - AHS Score 0–100, grade bands (A–F), confidence bands
   - Dimensions: solvency, behavioral consistency, operational stability, output quality
   - Data sources and cadence
   - "limited evidence ≠ adverse evidence" boundary definition
-->

_Section pending AHM contribution._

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

<!-- TODO (pablocactus): IRiskHook sketch from AHS side
   - How AHS feeds into ERC-8210's IRiskHook interface
   - Collateral recommendation based on AHS grade
-->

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

<!-- TODO (pablocactus): AHM rescan-cadence stability data
   - How AHS scores stabilize over repeated scans
   - Confidence band progression as evidence accumulates
-->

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

<!-- TODO (joint): Worked example using Job #4 / Cycle 4 with both layers visible
   - AHM scores the provider agent (AHS grade, confidence band, dimensions)
   - ThoughtProof verifies the deliverable (PoT/RV verdict, rationale)
   - Composition rule applied → binary settlement
   - On-chain settlement with reasonHash
   - Arweave evidence blocks linked
-->

_Section pending joint assembly after AHM sections are contributed._

---

## 9. Trade-offs and When Single Evaluation Suffices

<!-- TODO (pablocactus): When composed evaluation is overkill
   - Low-value jobs where single-evaluator is sufficient
   - Cost/latency overhead of dual evaluation
   - When AHM alone or ThoughtProof alone is the right choice
-->

_Section pending AHM contribution._

---

## What This Document Deliberately Does NOT Do

1. **Does not modify the binary primitive.** ALLOW/BLOCK stays binary. Composition is pre-output.
2. **Does not propose new on-chain contracts.** Maps to existing ASP primitives.
3. **Does not require both evaluators.** Single-evaluator settlement still works. Composition is additive.
