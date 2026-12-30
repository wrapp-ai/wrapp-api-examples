# Ψηφιακή διακίνηση

[English](digital-transport.md) · [Όλα τα παραδείγματα](../README.el.md)

Εκδίδεις το δελτίο αποστολής, δηλώνεις ότι έφυγαν τα αγαθά και κάποιος δηλώνει ότι έφτασαν.

## 1. Εκδίδεις το δελτίο αποστολής

| Payload | Πότε το χρειάζεσαι |
|---|---|
| [11](../payloads/11-delivery-note-9.3.json) | Απλό δελτίο αποστολής (9.3), με χωριστή τιμολόγηση |
| [09](../payloads/09-b2b-goods-invoice-and-delivery-note-1.1.json) | Τιμολόγιο που είναι και δελτίο αποστολής |
| [20](../payloads/20-eshop-receipt-and-delivery-note-11.1.json) | Απόδειξη e-shop που είναι και δελτίο αποστολής |

```bash
python3 python/issue.py payloads/11-delivery-note-9.3.json --issue
```

## 2. Δηλώνεις τη διακίνηση

Το `python/call.py` κάνει κάθε κλήση. **Εδώ δεν υπάρχει πρόχειρο**: κάθε POST φτάνει αμέσως στο myDATA. Στην
παραγωγή το script ζητά `--live`. Κάθε απάντηση έχει ένα `id`. Βάλε το εκεί που το επόμενο path γράφει `<id>`.

```bash
python3 python/call.py POST /digital_transports flows/digital-transport/sender-1-start.json \
  --var invoice_id=<id> --var plate=ΙΚΤ1234 --var carrier_vat=<το ΑΦΜ σου>
```

| Ποιος | Κλήση | JSON | Τι κάνει |
|---|---|---|---|
| Αποστολέας | `POST /digital_transports` | [sender-1](../flows/digital-transport/sender-1-start.json) | Ξεκινά τη διακίνηση με δικό σου φορτηγό |
| Αποστολέας | `POST /digital_transports/<id>/confirm_delivery` | [sender-2](../flows/digital-transport/sender-2-delivered.json) | Παραδόθηκαν όλα |
| Courier | `POST /digital_transports/pickup` | [carrier-1](../flows/digital-transport/carrier-1-pickup.json) | Παραλαμβάνει αγαθά άλλου, με το `my_data_qr_url` του δελτίου του |
| Courier | `POST /digital_transports/<id>/confirm_delivery` | [carrier-2](../flows/digital-transport/carrier-2-partial-delivery.json) | Παραδόθηκε μόνο ένα μέρος |

Πριν διαβάσεις την κατάσταση, και πριν από κάθε επόμενο βήμα, κάλεσε `POST /digital_transports/<id>/refresh`
χωρίς body. Ο παραλήπτης επιβεβαιώνει από τον δικό του λογαριασμό.
[13 πλήρη σενάρια, με επιστροφές και απορρίψεις](https://wrapp.ai/el/resources/paradeigmata-json-psifiaki-diakinisi-mydata-api).

Στήσε πρώτα τον δοκιμαστικό σου λογαριασμό: [βήματα 1 και 2](../README.el.md).
