# Εστίαση: από την παραγγελία στην απόδειξη

[English](restaurant.md) · [Όλα τα παραδείγματα](../README.el.md)

Κάθε παραγγελία που πάει από το τραπέζι στην κουζίνα είναι δελτίο παραγγελίας (8.6). Η απόδειξη στο τέλος το κλείνει.

| Βήμα | Κλήση | JSON |
|---|---|---|
| 1. Ανοίγεις το τραπέζι | `POST /catering_tables/open_table` | [open-table](../flows/restaurant/1-open-table.json), με `--var table=T12` |
| 2. Στέλνεις κάθε παραγγελία | `POST /invoices` | [21](../payloads/21-restaurant-order-slip-8.6.json), με το `id` του τραπεζιού |
| 3. Ο πελάτης πληρώνει | `POST /invoices` | [22](../payloads/22-restaurant-receipt-closes-order-slip-11.1.json), με το `id` του τραπεζιού και το `my_data_mark` της παραγγελίας |
| 4. Κλείνεις το τραπέζι | `POST /catering_tables/<id>/close` | κανένα |

Τα βήματα 2 και 3 γίνονται με τα scripts έκδοσης:

```bash
python3 python/issue.py payloads/21-restaurant-order-slip-8.6.json --issue --var catering_table_id=<id>
```

Μια απόδειξη μπορεί να κλείσει πολλές παραγγελίες: βάλε όλα τα ΜΑΡΚ τους στο `correlated_invoices`.

Το τραπέζι ανοίγει και κλείνει με:

```bash
python3 python/call.py POST /catering_tables/open_table flows/restaurant/1-open-table.json --var table=T12
python3 python/call.py POST /catering_tables/<id>/close
```

[Περισσότερα παραδείγματα εστίασης, ολόκληρα](https://wrapp.ai/el/resources/paradeigmata-json-paraggelioliipsia-mydata-api).

Στήσε πρώτα τον δοκιμαστικό σου λογαριασμό: [βήματα 1 και 2](../README.el.md).
