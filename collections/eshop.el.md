# E-shop: παραγγελίες, αποστολές, επιστροφές και πωλήσεις εξωτερικού

[English](eshop.md) · [Όλα τα παραδείγματα](../README.el.md)

Τα παραστατικά που χρειάζεται ένα e-shop, με τη σειρά που προκύπτουν.

| Πότε | Payload | Τύπος myDATA |
|---|---|---|
| Παραγγελία με δύο συντελεστές ΦΠΑ και μεταφορικά | [04](../payloads/04-eshop-order-with-shipping-11.1.json) | 11.1 |
| Παραγγελία με SKU και είδος με το κιλό | [05](../payloads/05-eshop-order-skus-and-weight-11.1.json) | 11.1 |
| Η απόδειξη είναι και δελτίο αποστολής | [20](../payloads/20-eshop-receipt-and-delivery-note-11.1.json) | 11.1 |
| Ο πελάτης είναι ελληνική επιχείρηση | [08](../payloads/08-b2b-goods-invoice-1.1.json) | 1.1 |
| Επιστρέφεται ένα είδος | [13](../payloads/13-eshop-partial-return-11.4.json) | 11.4 |
| Ιδιώτης σε άλλη χώρα της ΕΕ, με OSS | [16](../payloads/16-oss-goods-to-eu-consumer-11.1.json) | 11.1 |
| Ιδιώτης εκτός ΕΕ | [19](../payloads/19-export-to-consumer-outside-eu-11.1.json) | 11.1 |

```bash
python3 python/issue.py payloads/05-eshop-order-skus-and-weight-11.1.json --issue
python3 python/issue.py payloads/13-eshop-partial-return-11.4.json --issue --var original_mark=<my_data_mark>
```

Η επιστροφή δηλώνει ποια απόδειξη πιστώνει, στο `original_mark`. Βάλε τον αριθμό παραγγελίας ως `external_id`,
ώστε μια παραγγελία να μην πάρει ποτέ δύο αποδείξεις: `--external-id order-1001`.

Στέλνεις με δικό σου φορτηγό ή courier; Δες την [ψηφιακή διακίνηση](digital-transport.el.md).
[Από την παραγγελία στο παραστατικό, βήμα βήμα](https://wrapp.ai/el/resources/psifiopoiisi-lianikis-eshop-paraggelia-parastatiko).

Στήσε πρώτα τον δοκιμαστικό σου λογαριασμό: [βήματα 1 και 2](../README.el.md).
