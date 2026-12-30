#!/usr/bin/env bash
# Send one example payload to the Wrapp API with curl and jq.
#
#   bash curl/issue.sh payloads/01-retail-goods-11.1.json            # saves a draft
#   bash curl/issue.sh payloads/01-retail-goods-11.1.json --issue    # issues it to myDATA
#   bash curl/issue.sh payloads/12-retail-credit-note-11.4.json original_mark=<MARK>
#
# Reads API_EMAIL, API_KEY and, optionally, API_BASE_URL (default: staging).
set -euo pipefail

BASE="${API_BASE_URL:-https://staging.wrapp.ai/api/v1}"
FILE="${1:?Usage: bash curl/issue.sh <payload.json> [--issue] [name=value ...]}"
shift
: "${API_EMAIL:?Set API_EMAIL first, see .env.example}"
: "${API_KEY:?Set API_KEY first, see .env.example}"

DRAFT=true
VARS=$(jq -n --arg d "$(TZ=Europe/Athens date +%d-%m-%Y)" --arg t "$(TZ=Europe/Athens date +%H:%M)" \
  '{dispatch_date: $d, dispatch_time: $t}')
for arg in "$@"; do
  case "$arg" in
    --issue) DRAFT=false ;;
    *=*) VARS=$(jq --arg k "${arg%%=*}" --arg v "${arg#*=}" '.[$k] = $v' <<<"$VARS") ;;
    *) echo "Unknown argument: $arg" >&2; exit 1 ;;
  esac
done

# 1. Log in. The token lasts 24 hours: keep it, do not log in for every document.
TOKEN=$(jq -n '{email: env.API_EMAIL, api_key: env.API_KEY}' |
  curl -sS --fail-with-body "$BASE/login" -H 'Content-Type: application/json' -d @- |
  jq -er '.data.attributes.jwt') || { echo "Login failed" >&2; exit 1; }
AUTH="Authorization: Bearer $TOKEN"

# 2. Find the billing book for this document type: the same type, else 1.1 for 1.x and 2.1 for 2.x.
#    number is null on a book reserved for offline receipts.
if ! jq -e 'has("billing_book_id")' <<<"$VARS" >/dev/null; then
  TYPE=$(jq -r '.invoice_type_code' "$FILE")
  BOOK=$(curl -sS --fail-with-body "$BASE/billing_books" -H 'Accept: application/json' -H "$AUTH" |
    jq -er --arg t "$TYPE" '
      map(select(.number != null)) as $books
      | ([$t] + (if ($t | test("^[12]\\.")) then [$t[0:1] + ".1"] else [] end))
      | map(. as $k | $books[] | select(.invoice_type_code == $k) | .id) | first') ||
    { echo "No billing book for $TYPE. Create one with POST /billing_books." >&2; exit 1; }
  VARS=$(jq --arg v "$BOOK" '.billing_book_id = $v' <<<"$VARS")
fi

# 3. Fill the {{slots}}, add your own reference and send. After a timeout do not retry blindly:
#    GET /invoices/{external_id} says what happened.
EXTERNAL_ID="example-$(date +%s)-$RANDOM"
echo "external_id: $EXTERNAL_ID" >&2
BODY=$(jq --argjson vars "$VARS" --arg ext "$EXTERNAL_ID" --argjson draft "$DRAFT" '
  walk(if type == "string" and test("^\\{\\{\\w+\\}\\}$")
       then (.[2:-2]) as $k | $vars[$k] // error("Missing: \($k)=...")
       else . end)
  | .external_id = $ext | if $draft then .draft = true else . end' "$FILE")
ANSWER=$(curl -sS "$BASE/invoices" -H 'Content-Type: application/json' -H "$AUTH" -d @- <<<"$BODY")
jq . <<<"$ANSWER"
jq -e '(.errors // []) | length == 0' <<<"$ANSWER" >/dev/null
