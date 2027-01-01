import argparse, json
from .intake import judge, append_log

p = argparse.ArgumentParser(prog="stu", description="Stu intake judgment")
p.add_argument("text")
p.add_argument("--channel", default="cli")
p.add_argument("--origin", default="")
p.add_argument("--owner", action="store_true")
p.add_argument("--log", default="stu-log.jsonl")
a = p.parse_args()
j = judge(a.text, a.channel, a.origin, a.owner)
append_log(j, a.log)
print(json.dumps(j, indent=2, ensure_ascii=False))
