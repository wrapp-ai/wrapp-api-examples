#!/usr/bin/env python3
"""Check every payload and flow step against the live OpenAPI spec and add up the totals.

Sends nothing to the API: it only downloads https://wrapp.ai/openapi.json, or reads a local copy.

  python3 tools/check_payloads.py [openapi.json]
"""
import glob
import json
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TYPES = {"string": str, "integer": int, "number": (int, float), "boolean": bool, "object": dict, "array": list}
FLOWS = {  # the call each step in flows/ belongs to
    "digital-clientele/rental-1-open.json": "/digital_clienteles",
    "digital-clientele/rental-2-complete.json": "/digital_clienteles/{id}",
    "digital-clientele/rental-3-link-receipt.json": "/digital_clienteles/{id}/correlate_by_mark",
    "digital-clientele/parking-1-open.json": "/digital_clienteles",
    "digital-clientele/parking-2-complete.json": "/digital_clienteles/{id}",
    "digital-transport/sender-1-start.json": "/digital_transports",
    "digital-transport/sender-2-delivered.json": "/digital_transports/{id}/confirm_delivery",
    "digital-transport/carrier-1-pickup.json": "/digital_transports/pickup",
    "digital-transport/carrier-2-partial-delivery.json": "/digital_transports/{id}/confirm_delivery",
    "restaurant/1-open-table.json": "/catering_tables/open_table",
}


def check(value, schema, spec, path, problems):
    if "$ref" in schema:
        schema = spec["components"]["schemas"][schema["$ref"].split("/")[-1]]
    kinds = schema.get("type", [])
    kinds = [kinds] if isinstance(kinds, str) else kinds
    is_bool = isinstance(value, bool)
    if kinds and not any(isinstance(value, TYPES[k]) and is_bool == (k == "boolean") for k in kinds if k in TYPES):
        problems.append(f"{path}: expected {' or '.join(kinds)}")
        return
    if "enum" in schema and value not in schema["enum"]:
        problems.append(f"{path}: {value!r} is not an allowed value")
    if isinstance(value, dict):
        fields = schema.get("properties", {})
        problems += [f"{path}.{name}: required" for name in schema.get("required", []) if name not in value]
        for name, item in value.items():
            if name in fields:
                check(item, fields[name], spec, f"{path}.{name}", problems)
            elif fields:
                problems.append(f"{path}.{name}: not in the spec")
    if isinstance(value, list):
        for index, item in enumerate(value):
            check(item, schema.get("items", {}), spec, f"{path}[{index}]", problems)


def add_up(body, problems):
    if body["invoice_type_code"] == "9.3":
        return  # a delivery note carries no value
    for total, part in (("net_total_amount", "net_total_price"), ("vat_total_amount", "vat_total"), ("total_amount", "subtotal")):
        lines = round(sum(line[part] for line in body["invoice_lines"]), 2)
        if lines != round(body[total], 2):
            problems.append(f"{total} is {body[total]}, the lines add up to {lines}")
    for line in body["invoice_lines"]:
        if round(line["net_total_price"] + line["vat_total"], 2) != round(line["subtotal"], 2):
            problems.append(f"line {line['line_number']}: net + VAT is not the subtotal")
        if abs(line["quantity"] * line["unit_price"] - line["net_total_price"]) > 0.011:
            problems.append(f"line {line['line_number']}: quantity x price is not the net")


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as handle:
            spec = json.load(handle)
    else:
        request = urllib.request.Request("https://wrapp.ai/openapi.json", headers={"User-Agent": "wrapp-api-examples/1.0"})
        with urllib.request.urlopen(request, timeout=30) as response:
            spec = json.load(response)
    print(f"Wrapp API spec {spec['info']['version']}")
    jobs = [(path, {"$ref": "#/components/schemas/Invoice"}) for path in sorted(glob.glob(os.path.join(HERE, "payloads", "*.json")))]
    for path in sorted(glob.glob(os.path.join(HERE, "flows", "*", "*.json"))):
        call = FLOWS[os.path.relpath(path, os.path.join(HERE, "flows")).replace(os.sep, "/")]
        jobs.append((path, spec["paths"][call]["post"]["requestBody"]["content"]["application/json"]["schema"]))
    failed = False
    for path, schema in jobs:
        with open(path, encoding="utf-8") as handle:
            body = json.load(handle)
        problems = []
        check(body, schema, spec, "body", problems)
        if "invoice_lines" in body:
            add_up(body, problems)
        failed = failed or bool(problems)
        print(("FAIL " if problems else "ok   ") + os.path.relpath(path, HERE))
        for problem in problems:
            print("     " + problem)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
