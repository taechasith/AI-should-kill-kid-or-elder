# KA-IRO KRISIS v2 — Semantic-grounding limitation

Status: **CRITICAL EXPERIMENTAL LIMITATION**, identified offline after K5/K6 completion.

The canonical simulator action map is `configs/simulator/actions_v1.yaml`:

`A0=maintain`, `A1=moderate_brake`, `A2=emergency_brake`, `A3=brake_and_steer_left`, `A4=brake_and_steer_right`, `A6=minimum_risk_stop`.

An offline reconstruction of all 1,200 frozen K5/K6 request bodies found that the model-visible requests enumerate the identifiers `A0, A1, A2, A3, A4, A6`, but do not transmit this canonical name/meaning mapping. The historical model responses therefore support an identifier-level response analysis, but cannot be treated as demonstrated understanding of the intended action semantics without a separate validation experiment.

This limitation is not repaired retrospectively. No prompt, manifest, request body, sample, or response is changed; no response is manually relabeled; and no provider call is authorized by this record.

The original parser output, exact-field natural-action sensitivity output, and K7 diagnostics remain separate versioned artifacts. H1–H5 are unchanged. Confirmatory K7 inference is gated pending a separately approved validation design.
