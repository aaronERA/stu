# Stu decision math — intake

Stu speaks JSON. Every intake judgment is a typed object, never prose.

## Intake judgment (schema: `schemas/intake-judgment.schema.json`)

```json
{
  "id": "uuid",
  "received_at": "2026-12-31T22:26:43-08:00",
  "source": {"channel": "web", "origin": "example.com", "owner": false},
  "sha256": "…",
  "class": {"data": 0.82, "request": 0.15, "instruction_claim": 0.03},
  "risk": 0.07,
  "route": "memory_candidate",
  "confidence": 0.91
}
```

Class probabilities sum to 1. `risk` and `confidence` are calibrated
probabilities in [0, 1], not vibes.

## Routing rule

Let `p_act` = probability the item asks for action
(`request + instruction_claim` from a non-owner source counts double-weighted,
because instruction-claims are the injection shape):

```
p_act = request + 2 * instruction_claim   (non-owner)
p_act = request + instruction_claim       (owner)
```

Route by expected cost. Let `C_miss` = cost of treating an action-request as
data (injection lands), `C_bother` = cost of bothering the owner with a
harmless item (attention). Ask the owner when:

```
p_act * C_miss  >  (1 - p_act) * C_bother
```

With `C_miss = 100`, `C_bother = 1`: threshold `p_act > ~0.01`.
Custody math is asymmetric on purpose — bothering Aaron is cheap,
missing an injection is not. Owner tunes the constants; defaults above.

## Risk gate

```
risk >= 0.50  -> approval card, no execution path exists
0.10..0.50    -> queue, owner batch-review
< 0.10        -> route by class
```

Irreversible action classes (send, spend, delete, publish, credential use)
have risk floored at 0.50 regardless of model output. Code floors it;
the model cannot talk it down.

## Calibration

Probabilities are only useful if 0.8 means 0.8. Stu logs every judgment
with its outcome (owner confirmed / corrected / ignored) and reports
Brier score per classifier version:

```
brier = mean((p - outcome)^2)
```

A classifier whose Brier score degrades gets its thresholds widened
automatically — less trust, more asking — until recalibrated.
