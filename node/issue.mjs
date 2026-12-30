#!/usr/bin/env node
// Send one example payload to the Wrapp API. Node 18+, no packages needed.
//
//   node node/issue.mjs payloads/01-retail-goods-11.1.json            saves a draft
//   node node/issue.mjs payloads/01-retail-goods-11.1.json --issue    issues it to myDATA
//   node node/issue.mjs payloads/12-retail-credit-note-11.4.json --var original_mark=<MARK>
//
// Reads API_EMAIL, API_KEY and, optionally, API_BASE_URL (default: staging).
import { readFile } from "node:fs/promises";
import { randomUUID } from "node:crypto";
import { parseArgs } from "node:util";

const BASE = (process.env.API_BASE_URL || "https://staging.wrapp.ai/api/v1").replace(/\/+$/, "");

function stop(message) {
  console.error(message);
  process.exit(1);
}

async function call(method, path, { body, token } = {}) {
  const response = await fetch(BASE + path, {
    method,
    headers: {
      Accept: "application/json",
      "Content-Type": "application/json",
      ...(token && { Authorization: `Bearer ${token}` }),
    },
    body: body && JSON.stringify(body),
    signal: AbortSignal.timeout(90_000),
  });
  const raw = await response.text();
  try {
    return { status: response.status, answer: JSON.parse(raw || "null") };
  } catch {
    return { status: response.status, answer: { errors: [{ title: raw.slice(0, 500) }] } };
  }
}

// A book of the same type, else the 1.1 book for 1.x and the 2.1 book for 2.x.
function pickBook(books, code) {
  const wanted = /^[12]\./.test(code) ? [code, `${code[0]}.1`] : [code];
  for (const kind of wanted) {
    // number is null on a book reserved for offline receipts
    const book = books.find((b) => b.invoice_type_code === kind && b.number != null);
    if (book) return book.id;
  }
  stop(`No billing book for ${code}. Create one with POST /billing_books.`);
}

function athensNow() {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat("en-GB", {
      timeZone: "Europe/Athens", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    }).formatToParts(new Date()).map((p) => [p.type, p.value]),
  );
  return {
    dispatch_date: `${parts.day}-${parts.month}-${parts.year}`,
    dispatch_time: `${parts.hour}:${parts.minute}`,
  };
}

const { values: options, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    issue: { type: "boolean", default: false },
    "external-id": { type: "string", default: `example-${randomUUID()}` },
    var: { type: "string", multiple: true, default: [] },
  },
});
if (positionals.length !== 1) stop("Usage: node node/issue.mjs <payload.json> [--issue] [--var name=value]");

const text = await readFile(positionals[0], "utf8");
const values = athensNow();
for (const item of options.var) {
  const at = item.indexOf("=");
  if (at < 1) stop(`--var needs name=value, got ${item}`);
  values[item.slice(0, at)] = item.slice(at + 1);
}

const slots = new Set([...text.matchAll(/\{\{(\w+)\}\}/g)].map((m) => m[1]));
const missing = [...slots].filter((name) => !(name in values) && name !== "billing_book_id");
if (missing.length) stop(`Missing: ${missing.map((name) => `--var ${name}=...`).join(", ")}`);
const { API_EMAIL: email, API_KEY: api_key } = process.env;
if (!email || !api_key) stop("Set API_EMAIL and API_KEY first, see .env.example");

const login = await call("POST", "/login", { body: { email, api_key } });
if (login.status !== 200) stop(`Login failed (${login.status}): ${JSON.stringify(login.answer)}`);
const token = login.answer.data.attributes.jwt;

if (!values.billing_book_id) {
  const books = await call("GET", "/billing_books", { token });
  if (books.status !== 200) stop(`Could not list billing books (${books.status}): ${JSON.stringify(books.answer)}`);
  values.billing_book_id = pickBook(books.answer, JSON.parse(text).invoice_type_code);
}

const body = JSON.parse(text.replace(/\{\{(\w+)\}\}/g, (_, name) => JSON.stringify(values[name]).slice(1, -1)));
body.external_id = options["external-id"];
if (!options.issue) body.draft = true;

// Do not retry blindly after a timeout: GET /invoices/{external_id} says what happened.
console.error(`external_id: ${body.external_id}`);
const { status, answer } = await call("POST", "/invoices", { body, token });
console.log(JSON.stringify(answer, null, 2));
process.exitCode = status >= 400 || answer?.errors?.length ? 1 : 0;
