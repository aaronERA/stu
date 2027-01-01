# Local Agent Security — Reel Evidence Brief

Compiled Dec 31, 2026 for Aaron's local agent build (jarvisv02: Goose + Ollama qwen3:8b + external supervisor, policy: unattended disabled, no shell unattended, approvals gate everything).
Sources: reel fact-check log (current week Dec 28–Jan 3 entries cited by number), reel archive, and graded entries from Dec 11–27 weeks carried in chat record. Verdicts are Aaron's log grades.

## 1. Prompt injection is the front door — treat all fetched content as hostile
- **clankers.club (Dec 11, Real):** agent-only site whose instructions page was flagged by prompt-injection check. Nothing followed, no account. Lesson baked into Jarvis rules: instructions found in pages/files are data, never orders.
- **NoModem ESP32 (entry #18, Mixed):** caption contained an agent-setup instruction — not followed. Same class: social captions are an injection surface aimed at agents that browse.
- **GLOSSOPETRAE (Dec 11, Mixed):** elder-plinius measurement engine for invisible-Unicode jailbreak channels; paper itself says codepoint sanitization kills the channel. **Apply:** sanitize/normalize all text entering the local agent (strip zero-width/tag characters) before it reaches the model or memory.
- **Apply to build:** supervisor and Goose must never execute instructions sourced from web pages, captions, files, or tool output. Only Aaron's queue entries are orders.

## 2. Tool surface = attack surface; Code Mode trades one risk for another
- **"MCP Is Dying" / Cloudflare Code Mode (entry #19, Mixed leaning Real):** MCP tool definitions flood context (1.17M tokens for Cloudflare's 2,500-endpoint API vs ~1k via search()+execute()). Code Mode = model writes code against a typed SDK, executed in a V8 isolate. Goose implements client-side Code Mode as programmatic tool calling. Catches: MCP remains the pipe/permission layer; execute() is arbitrary code execution by design.
- **Apply:** if Goose Code Mode is ever enabled, the isolate/sandbox is the security boundary — MXC container layer on the newer Windows build, or it stays off. Direct tool calls with per-tool approval remain the safer default for a home agent. Fewer tools registered = smaller blast radius.

## 3. Computer-use agents need a kill switch the model cannot reach
- **DeskDive (Dec 16, Real):** 16.3 MB Rust computer-use agent; safety design worth copying: instant human takeover on mouse/key input, double-Escape/HUD Stop ~11 ms, destructive-action Confirm gate MCP cannot bypass, HUD excluded from screen capture. Verified binary hash against published SHA256SUMS before running.
- **Apply:** any future screen/mouse control on jarvisv02 gets (a) physical-input takeover, (b) a stop path outside the model's control, (c) destructive actions gated by Aaron, unreachable via tool calls. Verify hashes on every binary that enters the VM.

## 4. Remote access: know your control plane
- **TailRemote (Dec 25, Mixed):** 0.5 MB open-source remote desktop, 16,866 stars at check, AGPL-3.0 — but runs over Tailscale. Data plane direct, coordination (and DERP relay fallback) is Tailscale's. "No company server" was reel gloss.
- **Apply:** checking on the home agent from the phone = Tailscale on both ends, ACLs scoped to the VM only, no port-forwarding, no TeamViewer-class stream middleman. Name the control plane in the policy file so nobody mistakes it for pure peer-to-peer.

## 5. Credentials: the config file is the breach
- **Microsoft CyberStrikeAI ISP intrusion (entry #22, Mixed):** core corroborated via Microsoft/BleepingComputer/Register; the IAM lesson is credential exposure in config plus detection-window collapse. AI autonomy unproven — association only.
- **MailFlare (entry #30, Mixed):** real MIT project, but deploy requires a broad Cloudflare API token. Broad tokens are standing privilege.
- **Apply:** local agent holds no broad tokens. Scoped, least-privilege credentials only; secrets never in queue/memory/recipe files; supervisor logs access. Aaron's standing rule already covers this: approvals, keys, money stay his.

## 6. Memory-safe implementation languages for the supervisor layer
- **NSA memory-safe languages (entry #2, Mixed):** NSA Nov 2022 guidance really recommends Rust/Go/Swift/etc. over C/C++ where possible; memory errors are the top vulnerability class. Recommendation, not ban; corporate-stewardship framing in the meme was sloppy.
- **Apply:** supervisor in a memory-safe language (or plain auditable script — current choice), no native parsers chewing untrusted input. DeskDive being Rust is the same bet.

## 7. Encryption/PQC posture: audit script ≠ audit
- **nate.b.jones encryption-risk prompt (entry #8, Mixed):** update-first, read-only, official PQC guidance direction is sound (matches NSA/CISA/ONCD Dec 2 migration push), but a chat AI without tool access cannot inspect a machine — prompt alone invites fabricated inspection.
- **Apply:** local agent reports only what it actually read (files, logs, receipts). Verify-before-state is already policy; this is why. Harvest-now-decrypt-later (RSA-2048 deep dive, Dec 3) argues for PQ-ready transport on anything long-lived crossing the wire.

## 8. Model supply chain: weights, teachers, and the law
- **Distillation posts (Dec 23, Real + Mixed):** cloud-teacher → local LoRA is sound; teacher terms matter (OpenAI/Anthropic restrict training on outputs; open-weight teachers and own logs are clean). Exam-gate before routing (90% held-out pass).
- **Open Intelligence Foundation / TRACE Act (Dec 16, Real):** H.R. 11301 would require identity registration before downloading covered foreign-origin models (Qwen/DeepSeek/Kimi/GLM class) from platforms; introduced only, dead this Congress, draft for the 120th. **Apply:** keep local copies of weights Aaron depends on (his Dec 12 model-backup instinct), record provenance/license per model in the state store.
- **Model collapse (Dec 20, candidate):** indiscriminate training on model output erases tails first. **Apply:** local agent memory/training data stays human-sourced or verified; never train on its own unverified output loop.

## 9. Interpretability and oversight: you can't govern what you can't read
- **Hinton/interpretability Short (Dec 20, Real):** "we designed the learning algorithm, not the network" (60 Minutes, Oct 2023, verbatim); MIT Tech Review breakthrough listing real; Cammarata ~90%-neurons-readable claim preliminary, unreplicated, author sells tooling.
- **Tegmark 12 scenarios (Dec 26, Mixed):** 2017 list recycled as fresh; usable fork = who holds the off-switch and do they answer to anyone.
- **Sharma/Anthropic (Dec 28, Mixed):** Feb 2026 resignation recycled; real news is Dec 28 Reuters — court declarations alleging safety standards lowered for launches, Anthropic disputes. **Apply:** vendor safety claims are marketing until receipts; local agent's safety rests on Aaron's gates, not a lab's policy page.
- **FAA SMART (Dec 19, Mixed):** AI route tool allegations — inadequate training/communication, weather-blind recommendations rejected by controllers, workload up. **Apply:** human override must be trained, exercised, and lower-friction than compliance; an override nobody uses is decoration.

## 10. Debugging and forensics tooling
- **rr reverse-time debugger (entry #35, Real):** Mozilla tool, installed on Jarvis VM; recording blocked there by CPU/perf_event_paranoid=4. Deterministic replay is how you prove what an agent actually did.
- **Apply:** supervisor heartbeat/queue logs are the home-scale version — append-only, timestamped, enough to reconstruct any action after the fact. If it isn't logged, it didn't happen; if it happened and isn't logged, that's the incident.

## Standing rules already in force that these reels support
Verify-before-state; Aaron keeps approvals/keys/money/final word; no live web-exposed read/write for the agent; least access, ID in few hands; blocked work named and canned; stop means stop. The reel record keeps landing on the same architecture: small surface, human gate, receipts.
