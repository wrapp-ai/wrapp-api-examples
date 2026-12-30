# Digital transport of goods (ψηφιακή διακίνηση)

[Ελληνικά](digital-transport.el.md) · [All examples](../README.md)

You issue the delivery note, declare that the goods left, and someone declares that they arrived.

## 1. Issue the delivery note

| Payload | Use it for |
|---|---|
| [11](../payloads/11-delivery-note-9.3.json) | A plain delivery note (9.3), invoiced separately |
| [09](../payloads/09-b2b-goods-invoice-and-delivery-note-1.1.json) | An invoice that is also the delivery note |
| [20](../payloads/20-eshop-receipt-and-delivery-note-11.1.json) | An e-shop receipt that is also the delivery note |

```bash
python3 python/issue.py payloads/11-delivery-note-9.3.json --issue
```

## 2. Declare the transport

`python/call.py` makes each call. **There is no draft here**: every POST reaches myDATA at once. On production
the script asks for `--live`. Every answer carries an `id`. Put it where the next path says `<id>`.

```bash
python3 python/call.py POST /digital_transports flows/digital-transport/sender-1-start.json \
  --var invoice_id=<id> --var plate=ΙΚΤ1234 --var carrier_vat=<your VAT number>
```

| Who | Call | Body | What it does |
|---|---|---|---|
| Sender | `POST /digital_transports` | [sender-1](../flows/digital-transport/sender-1-start.json) | Starts the transport with your own truck |
| Sender | `POST /digital_transports/<id>/confirm_delivery` | [sender-2](../flows/digital-transport/sender-2-delivered.json) | Everything was delivered |
| Courier | `POST /digital_transports/pickup` | [carrier-1](../flows/digital-transport/carrier-1-pickup.json) | Picks up someone else's goods, from the `my_data_qr_url` of their note |
| Courier | `POST /digital_transports/<id>/confirm_delivery` | [carrier-2](../flows/digital-transport/carrier-2-partial-delivery.json) | Only part was delivered |

Before you read the status, and before each next step, call `POST /digital_transports/<id>/refresh` with no
body. The recipient confirms from their own account.
[13 full scenarios, with returns and rejections](https://wrapp.ai/en/resources/digital-delivery-note-mydata-api-json-examples).

Set up your test account first: [steps 1 and 2](../README.md).
