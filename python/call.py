#!/usr/bin/env python3
"""Make any call to the Wrapp API: the steps in flows/ and the lookups between them.

  python3 python/call.py GET /pos_devices
  python3 python/call.py POST /digital_clienteles flows/digital-clientele/rental-1-open.json --var plate=ΙΚΤ1234
  python3 python/call.py POST /digital_transports/<id>/refresh

These calls have no draft: a POST reaches myDATA at once. On production it needs --live.
"""
import argparse
import json
import os
import re
import sys

from issue import BASE, call


def main():
    parser = argparse.ArgumentParser(description="Make one call to the Wrapp API.")
    parser.add_argument("method", choices=["GET", "POST", "PUT", "DELETE"])
    parser.add_argument("path", help="for example /digital_clienteles")
    parser.add_argument("body", nargs="?", help="a JSON file; leave it out for a call with no body")
    parser.add_argument("--var", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--live", action="store_true", help="allow a change on production")
    args = parser.parse_args()

    if args.method != "GET" and "://staging." not in BASE and not args.live:
        sys.exit(f"{BASE} is not staging. Add --live if you mean it.")
    for name in ("API_EMAIL", "API_KEY"):
        if not os.environ.get(name):
            sys.exit(f"Set {name} first, see .env.example")

    body = None
    if args.body:
        with open(args.body, encoding="utf-8") as handle:
            text = handle.read()
        values = dict(item.split("=", 1) for item in args.var)
        missing = sorted(set(re.findall(r"\{\{(\w+)\}\}", text)) - set(values))
        if missing:
            sys.exit("Missing: " + ", ".join(f"--var {name}=..." for name in missing))
        for name, value in values.items():
            text = text.replace("{{%s}}" % name, json.dumps(value, ensure_ascii=False)[1:-1])
        body = json.loads(text)

    status, answer = call("POST", "/login", {"email": os.environ["API_EMAIL"], "api_key": os.environ["API_KEY"]})
    if status != 200:
        sys.exit(f"Login failed ({status}): {json.dumps(answer, ensure_ascii=False)}")
    status, answer = call(args.method, args.path, body, answer["data"]["attributes"]["jwt"])
    print(json.dumps(answer, ensure_ascii=False, indent=2))
    # myDATA can refuse a call with HTTP 200 and an errors list
    failed = status >= 400 or (isinstance(answer, dict) and answer.get("errors"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
