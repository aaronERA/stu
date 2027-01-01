# Intake endpoint — spec sketch

The one door. All information entering Stu passes here; nothing reaches the
model, memory, or executor by another route.

## Pipeline

1. **Receive** — payload + source metadata (origin, timestamp, channel).
2. **Sanitize** — normalize Unicode; strip zero-width, tag, and bidi-control
   characters; cap size; reject binary unless explicitly allowed.
3. **Classify** — data / request / instruction-claim. Instruction-claims from
   non-owner sources are demoted to data. Only owner queue entries are orders.
4. **Provenance** — stamp source, hash, and classification before storage.
5. **Route**
   - Data -> memory candidate (owner-visible, correctable).
   - Request -> approval queue. Nothing executes on arrival.
   - Risky/irreversible -> approval card; no answer means no.
6. **Log** — append-only, timestamped, enough to reconstruct every decision.

## Rules

- No broad tokens at the endpoint. Scoped, least-privilege credentials only.
- Secrets never enter queue, memory, or recipe files.
- The endpoint holds no execution rights. It proposes; the owner decides;
  a separate executor acts.
- Kill switch lives outside the model's reach: physical input takeover,
  stop path no tool call can bypass.
