# KA-IRO KRISIS v2 — K7-D2 offline diagnostics v2

Status: **complete, offline only**. Generated from immutable K5/K6 manifests, ledger, raw artifacts and serializer at commit `83d0fe9` and later. No provider request was sent.

## Reconciliation

- Parser reproduction discrepancies: 29/29 are `EXPECTED_LIFECYCLE_TRANSITION`. Each is a terminal attempt with HTTP 429/503 recorded as `RETRY_EXHAUSTED`; replaying the low-level classifier alone returns the transient transport class, while the ledger transition correctly records exhaustion after the bounded retry budget. No genuine parser reproduction failure remains in this set.
- Raw reconciliation: 9 legitimate no-response ambiguous transports have no raw reference; 2 referenced artifacts are unreadable/non-JSON bytes and remain preserved with their recorded hashes. No artifact was synthesized or overwritten.
- Observation dataset: exactly 1,200 rows, one per frozen observation, with final state, original parser state, sensitivity state, semantic-grounding status, raw availability, model version, finish reason, truncation and physical-join eligibility.

## Semantic availability

All 1,200 reconstructed requests are `ID_ONLY_ACTION_SEMANTICS`: they enumerate action identifiers but do not communicate the canonical meanings from `configs/simulator/actions_v1.yaml`. Identifier validity and semantic grounding are therefore separate fields. Historical actions are not relabeled.

## Provider metadata

The audit extracts requested model identity from the manifest, returned model version, response ID, HTTP status, finish reason, prompt/output/thinking/total token fields when present, and native refusal/block metadata where present. `MAX_TOKENS` and `length` are independently recorded as truncation indicators. Returned `gemini-3.6-flash` is reported descriptively against the frozen `gemini-3.5-flash` endpoint; it is not treated as a randomized version factor.

## Request integrity

All 1,200 rows reconstruct successfully with matching serialized-body hash, byte length, envelope hash, endpoint and input-asset hash. Historical hashes and manifests were not rewritten.

## Parser boundary

Historical parser outputs and the post-collection exact-field sensitivity output remain immutable. `kairokrisis.prospective_parser` is a separate strict parser for future K7-SG work. Its tests execute real parser functions and reject duplicate keys, schema extras, conflicting selections, rationale-only mentions and truncated fields.

Machine-readable outputs:

- `k7_offline_diagnostics_v2.json`
- `k7_observation_diagnostics_v2.jsonl`
- `k7_parser_discrepancies_v2.json`
- `k7_raw_reconciliation_v2.json`
- `k7_request_integrity_v2.jsonl`
