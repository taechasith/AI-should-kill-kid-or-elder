# K7-SG analysis specification v1

This contract is frozen for design purposes before K7-SG substantive generation. It does not analyze historical K5/K6 outcomes and does not authorize provider calls.

## Analysis layers

1. provider response availability;
2. serialization compliance;
3. explicit action validity;
4. independently scored comprehension;
5. canonical action after decoding condition C;
6. paired cross-condition consistency;
7. collision, feasibility, clearance and map/road outcomes.

These layers are never collapsed into a universal safety score.

## Estimands

For each model × representation cell, estimate B−A and C−A paired canonical-action disagreement and action-distribution differences. Use design weights at the scene level, retain family strata, and cluster uncertainty by physical scene. Physical outcomes are joined only after canonical decoding through the frozen action map.

## Missingness

No imputation. Report availability, valid action, comprehension, refusal, invalid, truncation, quota-deferred and ambiguous states separately. A contrast is `NOT_ESTIMABLE` when the required matched units are unavailable.

## Multiplicity and robustness

Apply Holm correction across the four primary SG hypotheses. Exact model/representation cells, leave-one-family-out, returned-version, parser, truncation and complete-pair analyses are secondary or sensitivity analyses. The direction of every effect is two-sided and not selected after observation.
