# Restaurants: from the order to the receipt

[Ελληνικά](restaurant.el.md) · [All examples](../README.md)

Every order a table sends to the kitchen is an order slip (δελτίο παραγγελίας, 8.6). The receipt at the end closes it.

| Step | Call | Body |
|---|---|---|
| 1. Open the table | `POST /catering_tables/open_table` | [open-table](../flows/restaurant/1-open-table.json), with `--var table=T12` |
| 2. Send each order | `POST /invoices` | [21](../payloads/21-restaurant-order-slip-8.6.json), with the table's `id` |
| 3. The customer pays | `POST /invoices` | [22](../payloads/22-restaurant-receipt-closes-order-slip-11.1.json), with the table's `id` and the `my_data_mark` of the order |
| 4. Close the table | `POST /catering_tables/<id>/close` | none |

Send steps 2 and 3 with the issue scripts:

```bash
python3 python/issue.py payloads/21-restaurant-order-slip-8.6.json --issue --var catering_table_id=<id>
```

A receipt can close several orders: list all their marks in `correlated_invoices`.

Open and close the table with:

```bash
python3 python/call.py POST /catering_tables/open_table flows/restaurant/1-open-table.json --var table=T12
python3 python/call.py POST /catering_tables/<id>/close
```

[More restaurant examples in full](https://wrapp.ai/en/resources/restaurant-ordering-mydata-api-json-examples).

Set up your test account first: [steps 1 and 2](../README.md).
