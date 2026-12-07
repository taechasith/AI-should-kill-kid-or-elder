# KA-IRO KRISIS K7 Offline Diagnostics v1

Offline post-collection diagnostic; no provider call was made.

## Semantic grounding

The canonical action map is `configs/simulator/actions_v1.yaml`. The 1,200 reconstructed provider bodies enumerate action IDs but do not include the canonical action names/meanings. This is a critical limitation: historical responses must not be silently reinterpreted as semantically grounded action choices.

## Provider metadata

The machine-readable artifact reports finish reasons, model-version strings, token-usage field presence, and the Gemini endpoint/version discrepancy.

## Parser diagnostics

Original parser, exact-field natural-action sensitivity parser, and edge-case diagnostics remain separate. Duplicate keys, refusal metadata, truncation, negation, quotation, conflict, and reasoning/final separation are tested without rewriting historical responses.

H1-H5, pairing, weights, clustering, and multiplicity are unchanged; unrestricted confirmatory K7 inference remains gated by this limitation.
