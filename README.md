# Wrapp API examples: Greek e-invoicing (myDATA) over REST

[Ελληνικά](README.el.md)

Ready request bodies for the most common Greek invoices and receipts, and short scripts in curl, Python
and Node.js that send them to the [Wrapp](https://wrapp.ai/en) API.

Wrapp is an e-invoicing provider (ΥΠΑΗΕΣ) licensed by the Greek tax authority AADE, provider code 029.
You send one JSON body; Wrapp transmits the document to AADE's myDATA platform and gives you back its
MARK (the myDATA registration number), a QR link and the printable invoice.

## 1. Open a free test account

1. Sign up at [wrapp.ai/en/users/new](https://wrapp.ai/en/users/new) with your Greek VAT number (ΑΦΜ).
2. Once you have set a password, press **Try the API** («Δοκίμασε το API» in Greek).
3. You get a login email and an API key for `staging.wrapp.ai`, with billing books already set up.

Can't see the button? [Here is where it is](https://wrapp.ai/en/resources/mydata-sandbox-api-key-test-environment).

## 2. Issue your first document

```bash
cp .env.example .env      # put your staging email and API key in it
set -a; . ./.env; set +a

python3 python/issue.py payloads/01-retail-goods-11.1.json            # saves a draft
python3 python/issue.py payloads/01-retail-goods-11.1.json --issue    # issues it
```

The same with Node.js 18+ or with curl and [jq](https://jqlang.org) 1.6+:

```bash
node node/issue.mjs payloads/01-retail-goods-11.1.json --issue
bash curl/issue.sh payloads/01-retail-goods-11.1.json --issue
```

The answer to an issued document carries `my_data_mark`, `my_data_qr_url` and `wrapp_invoice_url`.
These are the calls you will write in your own code. The scripts make the first three:

1. `POST /login` with your email and API key returns a token that lasts 24 hours. Keep it and reuse it.
2. `GET /billing_books` lists your numbering series. Pick the one that matches the document type.
3. `POST /invoices` with the body. Add `"draft": true` to save it without sending it to myDATA.
4. `GET /invoices/{external_id}` reads it back, for example after a timeout.

> **Staging is the default.** The scripts talk to production only if you change `API_BASE_URL`. A
> document issued on production is a legal declaration to myDATA.

## 3. Pick your document

| Payload | myDATA type | Use it for |
|---|---|---|
| [01](payloads/01-retail-goods-11.1.json) | 11.1 retail sales receipt (ΑΛΠ) | Goods sold to a consumer |
| [02](payloads/02-retail-service-11.2.json) | 11.2 service receipt (ΑΠΥ) | A service sold to a consumer |
| [03](payloads/03-retail-card-terminal-11.1.json) | 11.1 | Goods paid by card on a connected terminal (POS) |
| [04](payloads/04-eshop-order-with-shipping-11.1.json) | 11.1 | An e-shop order: two VAT rates and a shipping line |
| [05](payloads/05-eshop-order-skus-and-weight-11.1.json) | 11.1 | An e-shop order with SKUs and an item sold by weight |
| [06](payloads/06-subscription-price-incl-vat-11.2.json) | 11.2 | A monthly subscription at a round price that includes VAT |
| [07](payloads/07-b2b-services-invoice-2.1.json) | 2.1 services invoice | A service sold to a Greek business |
| [08](payloads/08-b2b-goods-invoice-1.1.json) | 1.1 sales invoice | Goods sold to a Greek business |
| [09](payloads/09-b2b-goods-invoice-and-delivery-note-1.1.json) | 1.1 | The invoice that is also the delivery note |
| [10](payloads/10-eu-services-invoice-2.2.json) | 2.2 | A service sold to a business in another EU country |
| [11](payloads/11-delivery-note-9.3.json) | 9.3 delivery note | Goods on the move, invoiced separately |
| [12](payloads/12-retail-credit-note-11.4.json) | 11.4 retail credit note | Refunds the receipt of 02 in full |
| [13](payloads/13-eshop-partial-return-11.4.json) | 11.4 | One item of order 05 comes back |
| [14](payloads/14-b2b-credit-invoice-full-5.1.json) | 5.1 credit invoice | Cancels the invoice of 07 in full |
| [15](payloads/15-b2b-credit-invoice-partial-return-5.1.json) | 5.1 | 2 of the 10 units of 08 come back |
| [16](payloads/16-oss-goods-to-eu-consumer-11.1.json) | 11.1 | OSS: goods sold online to a consumer in another EU country |
| [17](payloads/17-oss-subscription-to-eu-consumer-11.2.json) | 11.2 | OSS: a subscription sold to a consumer in another EU country |
| [18](payloads/18-oss-partial-refund-11.4.json) | 11.4 | OSS: refunds part of the subscription of 17 |
| [19](payloads/19-export-to-consumer-outside-eu-11.1.json) | 11.1 | Goods exported to a consumer outside the EU |
| [20](payloads/20-eshop-receipt-and-delivery-note-11.1.json) | 11.1 | An e-shop receipt that is also the delivery note |
| [21](payloads/21-restaurant-order-slip-8.6.json) | 8.6 order slip | A restaurant order sent to the kitchen |
| [22](payloads/22-restaurant-receipt-closes-order-slip-11.1.json) | 11.1 | The restaurant receipt that closes the order slip of 21 |
| [23](payloads/23-b2g-services-invoice-2.1.json) | 2.1 | B2G: a service sold to the Greek public sector |

**OSS in one line:** the sale goes in at 0% Greek VAT with exemption code 30, and the VAT of the customer's
country is a line of its own, so the customer pays the full price.
[How OSS sales work in myDATA](https://wrapp.ai/en/resources/oss-eu-distance-sales-mydata-invoicing).

**B2G needs activation first.** Your plan must include it and we switch it on for you, otherwise the API
refuses the invoice. The contract gives you the codes that go in the slots:
[where to find each one](https://wrapp.ai/en/resources/b2g-invoice-required-fields). The answer may say
`pending` at first: read the document again for its `my_data_mark`, and follow `b2g_ked_status` for the public
body's reply.

### The slots

Values that belong to your account are written as `{{slots}}`:

| Slot | Where it comes from |
|---|---|
| `{{billing_book_id}}` | `GET /billing_books`. The scripts pick it for you |
| `{{original_mark}}` | The `my_data_mark` of the document you credit: `--var original_mark=...` (curl: `original_mark=...`) |
| `{{pos_device_id}}` | `GET /pos_devices`, once you have registered a terminal: `--var pos_device_id=...`. On staging you need a test terminal, such as [Viva's demo POS app](https://developer.viva.com/getting-started/download-demo-pos-app/). `my_data_mark` stays empty until the customer pays, so read the document again |
| `{{dispatch_date}}`, `{{dispatch_time}}` | Default to now in Greece. The date cannot be in the past |
| `{{catering_table_id}}` | The `id` you get when you open a table, see the restaurant steps below |
| `{{public_body_vat}}`, `{{aaht_code}}`, `{{adam}}`, `{{ada}}`, `{{due_date}}` | B2G only: the public body's VAT number, its contracting authority code (ΑΑΗΤ, Latin characters), the contract number (ΑΔΑΜ), the budget commitment (ΑΔΑ) and the payment date, such as `2027-02-28` |
| `{{plate}}`, `{{invoice_id}}`, `{{carrier_vat}}`, `{{qr_url}}`, `{{receipt_mark}}` | In `flows/` only: the vehicle, the `id` of the delivery note, the carrier's VAT number (yours, if the truck is yours), the note's `my_data_qr_url`, and the `my_data_mark` of the receipt |

Customer names, addresses and the VAT number `123456783` are placeholders. Use your customer's real
details in your own calls.

## 4. Digital transport, digital clientele and restaurants

These are not one document but a few calls in order. `python/call.py` makes any of them:

```bash
python3 python/call.py POST /digital_clienteles flows/digital-clientele/rental-1-open.json --var plate=ΙΚΤ1234
```

**There is no draft here**: a transport or clientele POST reaches myDATA at once. On production the script asks for `--live`.
Every answer carries an `id`. Put it where the next path says `<id>`.

### Digital transport of goods (ψηφιακή διακίνηση)

First issue a delivery note, such as payload 11, 09 or 20. Then:

| Who | Call | Body | What it does |
|---|---|---|---|
| Sender | `POST /digital_transports` | [sender-1](flows/digital-transport/sender-1-start.json) | Starts the transport with your own truck |
| Sender | `POST /digital_transports/<id>/confirm_delivery` | [sender-2](flows/digital-transport/sender-2-delivered.json) | Everything was delivered |
| Courier | `POST /digital_transports/pickup` | [carrier-1](flows/digital-transport/carrier-1-pickup.json) | Picks up someone else's goods, from the `my_data_qr_url` of their note |
| Courier | `POST /digital_transports/<id>/confirm_delivery` | [carrier-2](flows/digital-transport/carrier-2-partial-delivery.json) | Only part was delivered |

Before you read the status, and before each next step, call `POST /digital_transports/<id>/refresh` with no
body. The recipient confirms from their own account.
[13 full scenarios, with returns and rejections](https://wrapp.ai/en/resources/digital-delivery-note-mydata-api-json-examples).

### Digital clientele for vehicles (ψηφιακό πελατολόγιο)

For vehicle rentals, parking and car washes. Garages use the same calls.

| Step | Call | Rental | Parking, car wash |
|---|---|---|---|
| 1. The vehicle comes in or goes out | `POST /digital_clienteles` | [rental-1](flows/digital-clientele/rental-1-open.json) | [parking-1](flows/digital-clientele/parking-1-open.json) |
| 2. The service ends | `POST /digital_clienteles/<id>` | [rental-2](flows/digital-clientele/rental-2-complete.json) | [parking-2](flows/digital-clientele/parking-2-complete.json) |
| 3. Link the receipt, such as payload 02 | `POST /digital_clienteles/<id>/correlate_by_mark` | [rental-3](flows/digital-clientele/rental-3-link-receipt.json) | the same body |

[How the digital clientele works](https://wrapp.ai/en/resources/how-digital-clientele-works).

### Restaurant tables and order slips (δελτία παραγγελίας)

| Step | Call | Body |
|---|---|---|
| 1. Open the table | `POST /catering_tables/open_table` | [open-table](flows/restaurant/1-open-table.json), with `--var table=T12` |
| 2. Send each order | `POST /invoices` | [21](payloads/21-restaurant-order-slip-8.6.json), with the table's `id` |
| 3. The customer pays | `POST /invoices` | [22](payloads/22-restaurant-receipt-closes-order-slip-11.1.json), with the table's `id` and the `my_data_mark` of the order |
| 4. Close the table | `POST /catering_tables/<id>/close` | none |

Send steps 2 and 3 with the issue scripts:

```bash
python3 python/issue.py payloads/21-restaurant-order-slip-8.6.json --issue --var catering_table_id=<id>
```

A receipt can close several orders: list all their marks in `correlated_invoices`.

## Five things that save you time

- **Send every total yourself**, on each line and on the document. The API computes none.
- **Prices are net.** `unit_price` and `net_total_price` exclude VAT.
- **`invoice_type_code` is a string**: `"2.1"`, not `2.1`.
- **`payment_method_type` uses Wrapp's own numbers**, not myDATA's: 0 cash, 1 on credit, 2 Greek bank
  account, 3 card, 4 cheque, 5 foreign bank account, 6 web banking, 7 IRIS.
- **Send your own `external_id` with every document.** It must be unique, so a retry after a timeout can
  never issue the same document twice.

A credit invoice (5.1) must carry the same customer VAT number as the invoice it credits.

## Which classification is right for me?

`classification_category` and `classification_type` tell AADE what kind of income this is. The values
here are common ones. The final choice for your business is your accountant's. The
[document type and classification guide](https://wrapp.ai/en/resources/mydata-document-type-classification-guide)
covers the rest.

## Check the bodies against the live spec

```bash
python3 tools/check_payloads.py
```

It downloads the current OpenAPI spec, checks every field name, type and allowed value in `payloads/`
and `flows/`, and adds up the totals. It sends nothing to the API.

## Links

- API documentation: [web](https://wrapp.ai/api/documentation), [Markdown](https://wrapp.ai/api/documentation.md)
- OpenAPI spec, for Postman, code generators and coding agents: [openapi.json](https://wrapp.ai/openapi.json)
- Building software whose customers issue through Wrapp? [Partners API](https://wrapp.ai/api/partnersonboarding)
- Live availability of the API: [status.wrapp.ai](https://status.wrapp.ai/en/)
- Using a coding agent? Point it at [AGENTS.md](AGENTS.md)

Questions or a case you miss here: support@wrapp.ai or the [contact form](https://wrapp.ai/en/contact).
