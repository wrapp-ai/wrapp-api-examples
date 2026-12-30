# For coding agents

You are looking at request bodies and scripts for the Wrapp API, which issues Greek invoices and receipts
to AADE myDATA.

1. The source of truth is the OpenAPI spec, https://wrapp.ai/openapi.json, then
   https://wrapp.ai/api/documentation.md. If a file here disagrees with them, follow them.
2. Start from the closest body in `payloads/` (the table is in `README.md`) and change the values. For a whole
   case (restaurant, e-shop, digital transport, vehicles) follow its page in `collections/`. Do not
   invent field names: the API ignores a field it does not know and lists it under `warnings`.
3. Work on `https://staging.wrapp.ai/api/v1`. A document issued on production is a legal declaration to
   myDATA: never issue there unless the person you work for asked for that document.
4. Save first with `"draft": true`, show the person the result, then issue it.
5. Send every total: `net_total_price`, `vat_total` and `subtotal` on each line; `net_total_amount`,
   `vat_total_amount`, `total_amount` and `payable_total_amount` on the document. The API computes none.
6. Send `invoice_type_code` as a string.
7. Send a unique `external_id` with each document. After a timeout, call `GET /invoices/{external_id}`
   before you send anything again.
8. Log in once and reuse the token for 24 hours. The limits are 50 requests a minute on staging and 500 on
   production, for the whole account. On a 429, wait for the `Retry-After` seconds.
9. Set your own User-Agent. The default one of Python's `urllib` is refused with a 403.
10. Read credentials from the environment. Never write them in code, logs or commits.
11. Ask the person which document type and classification apply. Their accountant has the final word.

12. `flows/` holds the steps of digital transport, digital clientele and restaurant tables. They have no
    draft: a transport or clientele POST reaches myDATA at once. Call `POST /digital_transports/{id}/refresh` with no body before you read a status.

After you edit a payload, run `python3 tools/check_payloads.py`.
