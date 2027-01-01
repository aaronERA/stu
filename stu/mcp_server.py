"""Stu MCP server (stdio JSON-RPC). Tool: judge_intake."""
import json, sys
from .intake import judge, append_log

TOOLS = [{"name": "judge_intake",
          "description": "Judge intake text before acting: sanitize, classify, route. "
                         "Returns typed JSON. approval_card means stop and ask owner.",
          "inputSchema": {"type": "object", "required": ["text"],
                          "properties": {"text": {"type": "string"},
                                         "channel": {"type": "string", "default": "web"},
                                         "origin": {"type": "string", "default": ""},
                                         "owner": {"type": "boolean", "default": False}}}}]

def handle(req):
    m, i = req.get("method"), req.get("id")
    if m == "initialize":
        return {"jsonrpc": "2.0", "id": i, "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "stu", "version": "0.1.0"}}}
    if m == "tools/list":
        return {"jsonrpc": "2.0", "id": i, "result": {"tools": TOOLS}}
    if m == "tools/call":
        a = req["params"].get("arguments", {})
        j = judge(a["text"], a.get("channel", "web"), a.get("origin", ""), a.get("owner", False))
        append_log(j)
        return {"jsonrpc": "2.0", "id": i, "result": {
            "content": [{"type": "text", "text": json.dumps(j)}]}}
    if i is not None:
        return {"jsonrpc": "2.0", "id": i,
                "error": {"code": -32601, "message": f"unknown method {m}"}}
    return None

def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        out = handle(json.loads(line))
        if out:
            sys.stdout.write(json.dumps(out) + "\n"); sys.stdout.flush()

if __name__ == "__main__":
    main()
