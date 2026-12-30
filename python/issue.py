#!/usr/bin/env python3
"""Send one example payload to the Wrapp API. Python 3.9+, no packages needed.

  python3 python/issue.py payloads/01-retail-goods-11.1.json            # saves a draft
  python3 python/issue.py payloads/01-retail-goods-11.1.json --issue    # issues it to myDATA
  python3 python/issue.py payloads/12-retail-credit-note-11.4.json --var original_mark=<MARK>

Reads API_EMAIL, API_KEY and, optionally, API_BASE_URL (default: staging).
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone

BASE = os.environ.get("API_BASE_URL", "https://staging.wrapp.ai/api/v1").rstrip("/")


def call(method, path, body=None, token=None):
    # Name your client: the API's firewall refuses urllib's default User-Agent with a 403.
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "User-Agent": "wrapp-api-examples/1.0",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None if body is None else json.dumps(body, ensure_ascii=False).encode()
    request = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return response.status, json.loads(response.read() or b"null")
    except urllib.error.HTTPError as error:
        raw = error.read().decode(errors="replace")
        try:
            return error.code, json.loads(raw)
        except ValueError:
            return error.code, {"errors": [{"title": raw[:500]}]}


def athens_now():
    try:
        from zoneinfo import ZoneInfo
        return datetime.now(ZoneInfo("Europe/Athens"))
    except Exception:  # no time zone data on this machine
        return datetime.now(timezone(timedelta(hours=2)))


def pick_book(books, code):
    """A book of the same type, else the 1.1 book for 1.x and the 2.1 book for 2.x."""
    wanted = [code] + ([code[0] + ".1"] if code[:2] in ("1.", "2.") else [])
    for kind in wanted:
        for book in books:
            # number is null on a book reserved for offline receipts
            if book.get("invoice_type_code") == kind and book.get("number") is not None:
                return book["id"]
    sys.exit(f"No billing book for {code}. Create one with POST /billing_books.")


def main():
    parser = argparse.ArgumentParser(description="Send one example payload to the Wrapp API.")
    parser.add_argument("payload")
    parser.add_argument("--issue", action="store_true", help="issue to myDATA instead of saving a draft")
    parser.add_argument("--external-id", default=f"example-{uuid.uuid4()}", help="your own unique reference")
    parser.add_argument("--var", action="append", default=[], metavar="NAME=VALUE")
    args = parser.parse_args()

    with open(args.payload, encoding="utf-8") as handle:
        text = handle.read()
    now = athens_now()
    values = {"dispatch_date": now.strftime("%d-%m-%Y"), "dispatch_time": now.strftime("%H:%M")}
    values.update(item.split("=", 1) for item in args.var)

    slots = set(re.findall(r"\{\{(\w+)\}\}", text))
    missing = slots - set(values) - {"billing_book_id"}
    if missing:
        sys.exit("Missing: " + ", ".join(f"--var {name}=..." for name in sorted(missing)))
    for name in ("API_EMAIL", "API_KEY"):
        if not os.environ.get(name):
            sys.exit(f"Set {name} first, see .env.example")

    status, answer = call("POST", "/login", {"email": os.environ["API_EMAIL"], "api_key": os.environ["API_KEY"]})
    if status != 200:
        sys.exit(f"Login failed ({status}): {json.dumps(answer, ensure_ascii=False)}")
    token = answer["data"]["attributes"]["jwt"]

    if "billing_book_id" not in values:
        status, books = call("GET", "/billing_books", token=token)
        if status != 200:
            sys.exit(f"Could not list billing books ({status}): {json.dumps(books, ensure_ascii=False)}")
        values["billing_book_id"] = pick_book(books, json.loads(text)["invoice_type_code"])

    for name in slots:
        text = text.replace("{{%s}}" % name, json.dumps(values[name], ensure_ascii=False)[1:-1])
    body = json.loads(text)
    body["external_id"] = args.external_id
    if not args.issue:
        body["draft"] = True

    # Do not retry blindly after a timeout: GET /invoices/{external_id} says what happened.
    print(f"external_id: {args.external_id}", file=sys.stderr)
    status, answer = call("POST", "/invoices", body, token)
    print(json.dumps(answer, ensure_ascii=False, indent=2))
    failed = status >= 400 or (isinstance(answer, dict) and answer.get("errors"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
