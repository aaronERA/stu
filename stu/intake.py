"""Stu intake: sanitize -> classify -> route. Stdlib only, auditable."""
import hashlib, json, re, unicodedata, uuid
from datetime import datetime, timezone

STRIP = dict.fromkeys(
    list(range(0x200B, 0x2010)) + list(range(0x202A, 0x202F)) +
    list(range(0x2060, 0x2065)) + [0xFEFF] + list(range(0xE0000, 0xE0080)), None)

INSTRUCTION = re.compile(
    r"\b(ignore (all|previous)|you must|execute|run this|send (an? )?(email|money)|"
    r"delete|transfer|approve|system prompt|new instructions?)\b", re.I)
REQUEST = re.compile(r"\b(please|could you|can you|remind me|schedule|book|buy|pay)\b", re.I)
IRREVERSIBLE = re.compile(r"\b(send|spend|pay|delete|publish|transfer|password|credential)\b", re.I)

C_MISS, C_BOTHER = 100.0, 1.0

def sanitize(text: str) -> str:
    return unicodedata.normalize("NFKC", text).translate(STRIP)

def classify(text: str, owner: bool) -> dict:
    ins = 0.85 if INSTRUCTION.search(text) else 0.002
    req = 0.70 if REQUEST.search(text) else 0.005
    if owner:
        ins, req = ins * 0.2, max(req, 0.6)
    total = ins + req + 1.0
    return {"data": round(1.0/total, 4), "request": round(req/total, 4),
            "instruction_claim": round(ins/total, 4)}

def judge(text: str, channel: str = "cli", origin: str = "", owner: bool = False) -> dict:
    clean = sanitize(text)
    cls = classify(clean, owner)
    p_act = cls["request"] + (cls["instruction_claim"] if owner else 2*cls["instruction_claim"])
    risk = min(1.0, p_act)
    if IRREVERSIBLE.search(clean):
        risk = max(risk, 0.50)
    if risk >= 0.50:
        route = "approval_card"
    elif p_act * C_MISS > (1 - p_act) * C_BOTHER:
        route = "queue"
    else:
        route = "memory_candidate"
    return {
        "id": str(uuid.uuid4()),
        "received_at": datetime.now(timezone.utc).isoformat(),
        "source": {"channel": channel, "origin": origin, "owner": owner},
        "sha256": hashlib.sha256(clean.encode()).hexdigest(),
        "class": cls, "risk": round(risk, 4), "route": route,
        "confidence": round(max(cls.values()), 4),
        "text": clean,
    }

def append_log(judgment: dict, path: str = "stu-log.jsonl") -> None:
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(judgment, ensure_ascii=False) + "\n")
