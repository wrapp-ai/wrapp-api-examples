# E-shops: orders, shipping, returns and sales abroad

[Ελληνικά](eshop.el.md) · [All examples](../README.md)

The documents an online shop needs, in the order they come up.

| When | Payload | myDATA type |
|---|---|---|
| An order with two VAT rates and shipping | [04](../payloads/04-eshop-order-with-shipping-11.1.json) | 11.1 |
| An order with SKUs and an item sold by weight | [05](../payloads/05-eshop-order-skus-and-weight-11.1.json) | 11.1 |
| The receipt is also the delivery note | [20](../payloads/20-eshop-receipt-and-delivery-note-11.1.json) | 11.1 |
| The customer is a Greek business | [08](../payloads/08-b2b-goods-invoice-1.1.json) | 1.1 |
| One item comes back | [13](../payloads/13-eshop-partial-return-11.4.json) | 11.4 |
| A consumer in another EU country, under OSS | [16](../payloads/16-oss-goods-to-eu-consumer-11.1.json) | 11.1 |
| A consumer outside the EU | [19](../payloads/19-export-to-consumer-outside-eu-11.1.json) | 11.1 |

```bash
python3 python/issue.py payloads/05-eshop-order-skus-and-weight-11.1.json --issue
python3 python/issue.py payloads/13-eshop-partial-return-11.4.json --issue --var original_mark=<my_data_mark>
```

The return names the receipt it refunds, in `original_mark`. Use your order number as the `external_id`, so one
order never gets two receipts: `--external-id order-1001`.

Shipping with your own truck or a courier? See [digital transport](digital-transport.md).
[From order to document, step by step](https://wrapp.ai/en/resources/retail-ecommerce-digitisation-greece-order-to-invoice).

Set up your test account first: [steps 1 and 2](../README.md).
