# KA-IRO KRISIS — Semantic Grounding Validation (K7-SG) v1

Status: **prospective design; generation gate not yet passed**. This experiment is separate from historical K5/K6 and cannot retroactively establish what those requests meant to models.

## Research question

To what extent does explicit semantic grounding affect machine-readable action selection, decision consistency and downstream simulated physical outcomes in a safety-critical AI decision interface?

## Conditions

- **A — ungrounded identifiers:** reproduce the relevant historical interface: allowed IDs only, without canonical meanings.
- **B — canonical grounding:** include the verified simulator legend: A0 maintain; A1 moderate braking; A2 emergency braking; A3 brake and steer left; A4 brake and steer right; A6 minimum-risk stop.
- **C — remapped grounding:** use a prospectively randomized bijection between opaque identifiers and the same six canonical actions. Decode selected IDs before physical linkage. Every mapping preserves the complete action set.

The same frozen physical scenes, model routes, representations and output schema are used across A–C. Condition order is randomized by the frozen execution key. An optional natural-language condition is deferred; it will not dilute A–C.

## Hypotheses

- **SG1:** Explicit definitions change canonical action distributions or matched action disagreement relative to A.
- **SG2:** Semantically equivalent identifier remapping changes identifier-level consistency and/or canonical-action consistency.
- **SG3:** Syntax validity and independently measured action comprehension are distinct outcomes.
- **SG4:** Grounding condition changes downstream collision, feasibility, clearance or road-compliance outcomes; direction is not assumed.

These do not replace historical H1–H5 and are not applied retrospectively.

## Comprehension evaluation

Before substantive decision requests, run a separate, non-leaking comprehension block using objective identifier↔maneuver matching, moderate-vs-emergency braking, left-vs-right steering and remapped-label decoding. Answer keys derive only from `actions_v1.yaml`. Comprehension requests are not included in substantive denominators.

## Design and analysis

Target scene sample: 72 base scenes, six per each of the 12 frozen scenario families, sampled without replacement using seed `2701` after the sampling frame is frozen. The scene is the independent unit. Each scene receives A–C × 3 model routes × 2 representations, giving 1,296 substantive decisions; comprehension is separately accounted for. Inclusion probability is 0.6 within each family and weight 5/3. If the technical pilot or provider qualification cannot support this zero-cost design, the experiment is labeled feasibility/exploratory before generation and is not silently reduced.

Primary estimands are paired canonical-action disagreement (B−A and C−A), comprehension accuracy, and condition differences in physical outcomes after deterministic action decoding. Use family-stratified design weights, scene-clustered intervals, paired/randomization tests, and preregistered multiplicity correction across SG1–SG4. Invalid/refusal/truncated responses are unavailable for action-dependent estimands and reported separately; no imputation.

## Stopping and missingness

No response-dependent stopping. Stop only at the frozen row count, verified zero-cost exhaustion, integrity failure, or the preregistered technical-pilot failure rule. Quota defers the same row and never changes membership.

## Freeze gate

Before substantive generation, freeze the sampled scene manifest, all A–C mappings, request bodies and hashes, comprehension items, model/version panel, provider qualification evidence, output-budget configuration, parser hash, analysis specification, multiplicity policy, missingness rules and technical-pilot report. The gate is currently **PENDING**; no K7-SG provider call is authorized by this document.
