# Παραδείγματα Wrapp API: ηλεκτρονική τιμολόγηση myDATA με REST

[English](README.md)

Έτοιμα JSON για τα πιο συχνά ελληνικά τιμολόγια και αποδείξεις, και μικρά scripts σε curl, Python και
Node.js που τα στέλνουν στο API του [Wrapp](https://wrapp.ai/el).

Το Wrapp είναι πάροχος ηλεκτρονικής τιμολόγησης (ΥΠΑΗΕΣ) με άδεια από την ΑΑΔΕ, κωδικός παρόχου 029.
Στέλνεις ένα JSON. Το Wrapp διαβιβάζει το παραστατικό στο myDATA και σου επιστρέφει το ΜΑΡΚ, το QR και
το εκτυπώσιμο παραστατικό.

## 1. Άνοιξε δωρεάν δοκιμαστικό λογαριασμό

1. Κάνε εγγραφή στο [wrapp.ai/el/users/new](https://wrapp.ai/el/users/new) με το ΑΦΜ σου.
2. Μόλις ορίσεις κωδικό, πάτα **«Δοκίμασε το API»**.
3. Παίρνεις email σύνδεσης και API key για το `staging.wrapp.ai`, με τα μπλοκ ήδη στημένα.

Δεν βλέπεις το κουμπί; [Εδώ είναι](https://wrapp.ai/el/resources/dokimastiko-api-key-staging-mydata).

## 2. Κόψε το πρώτο σου παραστατικό

```bash
cp .env.example .env      # βάλε το email και το API key του staging
set -a; . ./.env; set +a

python3 python/issue.py payloads/01-retail-goods-11.1.json            # αποθηκεύει πρόχειρο
python3 python/issue.py payloads/01-retail-goods-11.1.json --issue    # το εκδίδει
```

Το ίδιο με Node.js 18+ ή με curl και [jq](https://jqlang.org) 1.6+:

```bash
node node/issue.mjs payloads/01-retail-goods-11.1.json --issue
bash curl/issue.sh payloads/01-retail-goods-11.1.json --issue
```

Η απάντηση σε ένα παραστατικό που εκδόθηκε έχει `my_data_mark`, `my_data_qr_url` και `wrapp_invoice_url`.
Αυτές είναι οι κλήσεις που θα γράψεις και στον δικό σου κώδικα. Τα scripts κάνουν τις τρεις πρώτες:

1. `POST /login` με το email και το API key σου: επιστρέφει token που ισχύει 24 ώρες. Κράτησέ το.
2. `GET /billing_books`: τα μπλοκ σου. Διάλεξε αυτό που ταιριάζει στον τύπο παραστατικού.
3. `POST /invoices` με το JSON. Με `"draft": true` αποθηκεύεται χωρίς να σταλεί στο myDATA.
4. `GET /invoices/{external_id}`: το διαβάζεις ξανά, για παράδειγμα μετά από timeout.

> **Το staging είναι η προεπιλογή.** Τα scripts μιλούν με την παραγωγή μόνο αν αλλάξεις το
> `API_BASE_URL`. Ένα παραστατικό στην παραγωγή είναι νόμιμη δήλωση στο myDATA.

## 3. Διάλεξε παραστατικό

| Payload | Τύπος myDATA | Πότε το χρειάζεσαι |
|---|---|---|
| [01](payloads/01-retail-goods-11.1.json) | 11.1 ΑΛΠ | Πώληση αγαθών σε ιδιώτη |
| [02](payloads/02-retail-service-11.2.json) | 11.2 ΑΠΥ | Υπηρεσία σε ιδιώτη |
| [03](payloads/03-retail-card-terminal-11.1.json) | 11.1 | Αγαθά με κάρτα σε συνδεδεμένο τερματικό (POS) |
| [04](payloads/04-eshop-order-with-shipping-11.1.json) | 11.1 | Παραγγελία e-shop: δύο συντελεστές ΦΠΑ και μεταφορικά |
| [05](payloads/05-eshop-order-skus-and-weight-11.1.json) | 11.1 | Παραγγελία e-shop με SKU και είδος με το κιλό |
| [06](payloads/06-subscription-price-incl-vat-11.2.json) | 11.2 | Μηνιαία συνδρομή με στρογγυλή τιμή που περιέχει ΦΠΑ |
| [07](payloads/07-b2b-services-invoice-2.1.json) | 2.1 Τιμολόγιο παροχής υπηρεσιών | Υπηρεσία σε ελληνική επιχείρηση |
| [08](payloads/08-b2b-goods-invoice-1.1.json) | 1.1 Τιμολόγιο πώλησης | Αγαθά σε ελληνική επιχείρηση |
| [09](payloads/09-b2b-goods-invoice-and-delivery-note-1.1.json) | 1.1 | Τιμολόγιο που είναι και δελτίο αποστολής |
| [10](payloads/10-eu-services-invoice-2.2.json) | 2.2 | Υπηρεσία σε επιχείρηση άλλης χώρας της ΕΕ |
| [11](payloads/11-delivery-note-9.3.json) | 9.3 Δελτίο αποστολής | Διακίνηση αγαθών που τιμολογούνται χωριστά |
| [12](payloads/12-retail-credit-note-11.4.json) | 11.4 Πιστωτικό λιανικής | Επιστρέφει ολόκληρη την απόδειξη του 02 |
| [13](payloads/13-eshop-partial-return-11.4.json) | 11.4 | Επιστρέφεται ένα είδος από την παραγγελία του 05 |
| [14](payloads/14-b2b-credit-invoice-full-5.1.json) | 5.1 Πιστωτικό τιμολόγιο | Ακυρώνει ολόκληρο το τιμολόγιο του 07 |
| [15](payloads/15-b2b-credit-invoice-partial-return-5.1.json) | 5.1 | Επιστρέφονται 2 από τα 10 τεμάχια του 08 |
| [16](payloads/16-oss-goods-to-eu-consumer-11.1.json) | 11.1 | OSS: αγαθά online σε ιδιώτη άλλης χώρας της ΕΕ |
| [17](payloads/17-oss-subscription-to-eu-consumer-11.2.json) | 11.2 | OSS: συνδρομή σε ιδιώτη άλλης χώρας της ΕΕ |
| [18](payloads/18-oss-partial-refund-11.4.json) | 11.4 | OSS: επιστρέφει μέρος της συνδρομής του 17 |
| [19](payloads/19-export-to-consumer-outside-eu-11.1.json) | 11.1 | Εξαγωγή αγαθών σε ιδιώτη εκτός ΕΕ |
| [20](payloads/20-eshop-receipt-and-delivery-note-11.1.json) | 11.1 | Απόδειξη e-shop που είναι και δελτίο αποστολής |
| [21](payloads/21-restaurant-order-slip-8.6.json) | 8.6 Δελτίο παραγγελίας | Παραγγελία εστιατορίου που πάει στην κουζίνα |
| [22](payloads/22-restaurant-receipt-closes-order-slip-11.1.json) | 11.1 | Η απόδειξη που κλείνει το δελτίο παραγγελίας του 21 |
| [23](payloads/23-b2g-services-invoice-2.1.json) | 2.1 | B2G: υπηρεσία προς φορέα του Δημοσίου |

**Το OSS με μια πρόταση:** η πώληση μπαίνει με ΦΠΑ 0% και κωδικό απαλλαγής 30, και ο ΦΠΑ της χώρας του
πελάτη είναι ξεχωριστή γραμμή, ώστε ο πελάτης να πληρώνει την πλήρη τιμή.
[Πώς δηλώνονται οι πωλήσεις OSS στο myDATA](https://wrapp.ai/el/resources/oss-poliseis-eks-apostaseos-mydata).

**Το B2G θέλει πρώτα ενεργοποίηση.** Πρέπει να το περιλαμβάνει το πακέτο σου και να σου το ανοίξουμε εμείς,
αλλιώς το API δεν δέχεται το τιμολόγιο. Οι κωδικοί για τα slots βγαίνουν από τη σύμβαση:
[πού βρίσκεις τον καθένα](https://wrapp.ai/el/resources/stoicheia-timologiou-dimosiou-b2g). Η απάντηση μπορεί
στην αρχή να γράφει `pending`: διάβασε ξανά το παραστατικό για το `my_data_mark` και δες στο `b2g_ked_status`
τι απάντησε ο φορέας.

### Τα πεδία που συμπληρώνεις

Ό,τι ανήκει στον δικό σου λογαριασμό είναι γραμμένο ως `{{slot}}`:

| Slot | Από πού το παίρνεις |
|---|---|
| `{{billing_book_id}}` | `GET /billing_books`. Τα scripts το βρίσκουν μόνα τους |
| `{{original_mark}}` | Το `my_data_mark` του παραστατικού που πιστώνεις: `--var original_mark=...` (στο curl: `original_mark=...`) |
| `{{pos_device_id}}` | `GET /pos_devices`, αφού δηλώσεις τερματικό: `--var pos_device_id=...`. Στο staging χρειάζεσαι δοκιμαστικό τερματικό, όπως το [demo POS app της Viva](https://developer.viva.com/getting-started/download-demo-pos-app/). Το `my_data_mark` μένει κενό μέχρι να πληρώσει ο πελάτης, οπότε διάβασε ξανά το παραστατικό |
| `{{dispatch_date}}`, `{{dispatch_time}}` | Αν δεν τα δώσεις, μπαίνει η τρέχουσα ώρα Ελλάδας. Η ημερομηνία δεν μπορεί να είναι παλιά |
| `{{catering_table_id}}` | Το `id` που παίρνεις όταν ανοίγεις τραπέζι, δες τα βήματα της εστίασης πιο κάτω |
| `{{public_body_vat}}`, `{{aaht_code}}`, `{{adam}}`, `{{ada}}`, `{{due_date}}` | Μόνο για B2G: το ΑΦΜ του φορέα, ο κωδικός ΑΑΗΤ (με λατινικούς χαρακτήρες), ο ΑΔΑΜ της σύμβασης, ο ΑΔΑ της ανάληψης υποχρέωσης και η ημερομηνία πληρωμής, όπως `2027-02-28` |
| `{{plate}}`, `{{invoice_id}}`, `{{carrier_vat}}`, `{{qr_url}}`, `{{receipt_mark}}` | Μόνο στο `flows/`: το όχημα, το `id` του δελτίου, το ΑΦΜ του μεταφορέα (το δικό σου, αν το φορτηγό είναι δικό σου), το `my_data_qr_url` του δελτίου και το `my_data_mark` της απόδειξης |

Τα ονόματα πελατών, οι διευθύνσεις και το ΑΦΜ `123456783` είναι ενδεικτικά. Στις δικές σου κλήσεις βάλε τα
πραγματικά στοιχεία του πελάτη σου.

## 4. Ψηφιακή διακίνηση, ψηφιακό πελατολόγιο και εστίαση

Εδώ δεν στέλνεις ένα παραστατικό αλλά μερικές κλήσεις με τη σειρά. Το `python/call.py` τις κάνει όλες:

```bash
python3 python/call.py POST /digital_clienteles flows/digital-clientele/rental-1-open.json --var plate=ΙΚΤ1234
```

**Εδώ δεν υπάρχει πρόχειρο**: κάθε POST διακίνησης ή πελατολογίου φτάνει αμέσως στο myDATA. Στην παραγωγή το script ζητά `--live`.
Κάθε απάντηση έχει ένα `id`. Βάλε το εκεί που το επόμενο path γράφει `<id>`.

### Ψηφιακή διακίνηση

Πρώτα εκδίδεις δελτίο αποστολής, όπως τα 11, 09 ή 20. Μετά:

| Ποιος | Κλήση | JSON | Τι κάνει |
|---|---|---|---|
| Αποστολέας | `POST /digital_transports` | [sender-1](flows/digital-transport/sender-1-start.json) | Ξεκινά τη διακίνηση με δικό σου φορτηγό |
| Αποστολέας | `POST /digital_transports/<id>/confirm_delivery` | [sender-2](flows/digital-transport/sender-2-delivered.json) | Παραδόθηκαν όλα |
| Courier | `POST /digital_transports/pickup` | [carrier-1](flows/digital-transport/carrier-1-pickup.json) | Παραλαμβάνει αγαθά άλλου, με το `my_data_qr_url` του δελτίου του |
| Courier | `POST /digital_transports/<id>/confirm_delivery` | [carrier-2](flows/digital-transport/carrier-2-partial-delivery.json) | Παραδόθηκε μόνο ένα μέρος |

Πριν διαβάσεις την κατάσταση, και πριν από κάθε επόμενο βήμα, κάλεσε `POST /digital_transports/<id>/refresh`
χωρίς body. Ο παραλήπτης επιβεβαιώνει από τον δικό του λογαριασμό.
[13 πλήρη σενάρια, με επιστροφές και απορρίψεις](https://wrapp.ai/el/resources/paradeigmata-json-psifiaki-diakinisi-mydata-api).

### Ψηφιακό πελατολόγιο οχημάτων

Για ενοικιάσεις οχημάτων, πάρκινγκ και πλυντήρια. Τα συνεργεία χρησιμοποιούν τις ίδιες κλήσεις.

| Βήμα | Κλήση | Ενοικίαση | Πάρκινγκ, πλυντήριο |
|---|---|---|---|
| 1. Το όχημα μπαίνει ή παραδίδεται | `POST /digital_clienteles` | [rental-1](flows/digital-clientele/rental-1-open.json) | [parking-1](flows/digital-clientele/parking-1-open.json) |
| 2. Η υπηρεσία ολοκληρώνεται | `POST /digital_clienteles/<id>` | [rental-2](flows/digital-clientele/rental-2-complete.json) | [parking-2](flows/digital-clientele/parking-2-complete.json) |
| 3. Συνδέεις την απόδειξη, όπως η 02 | `POST /digital_clienteles/<id>/correlate_by_mark` | [rental-3](flows/digital-clientele/rental-3-link-receipt.json) | το ίδιο JSON |

[Πώς λειτουργεί το ψηφιακό πελατολόγιο](https://wrapp.ai/el/resources/pos-leitourgei-to-psifiako-pelatologio).

### Τραπέζια και δελτία παραγγελίας εστίασης

| Βήμα | Κλήση | JSON |
|---|---|---|
| 1. Ανοίγεις το τραπέζι | `POST /catering_tables/open_table` | [open-table](flows/restaurant/1-open-table.json), με `--var table=T12` |
| 2. Στέλνεις κάθε παραγγελία | `POST /invoices` | [21](payloads/21-restaurant-order-slip-8.6.json), με το `id` του τραπεζιού |
| 3. Ο πελάτης πληρώνει | `POST /invoices` | [22](payloads/22-restaurant-receipt-closes-order-slip-11.1.json), με το `id` του τραπεζιού και το `my_data_mark` της παραγγελίας |
| 4. Κλείνεις το τραπέζι | `POST /catering_tables/<id>/close` | κανένα |

Τα βήματα 2 και 3 γίνονται με τα scripts έκδοσης:

```bash
python3 python/issue.py payloads/21-restaurant-order-slip-8.6.json --issue --var catering_table_id=<id>
```

Μια απόδειξη μπορεί να κλείσει πολλές παραγγελίες: βάλε όλα τα ΜΑΡΚ τους στο `correlated_invoices`.

## Πέντε πράγματα που σου γλιτώνουν χρόνο

- **Στείλε εσύ όλα τα σύνολα**, σε κάθε γραμμή και στο παραστατικό. Το API δεν υπολογίζει κανένα.
- **Οι τιμές είναι καθαρές.** Τα `unit_price` και `net_total_price` δεν περιέχουν ΦΠΑ.
- **Το `invoice_type_code` είναι κείμενο**: `"2.1"`, όχι `2.1`.
- **Το `payment_method_type` έχει τη δική μας αρίθμηση**, όχι του myDATA: 0 μετρητά, 1 επί πιστώσει,
  2 ελληνικός λογαριασμός, 3 κάρτα, 4 επιταγή, 5 λογαριασμός εξωτερικού, 6 web banking, 7 IRIS.
- **Στείλε δικό σου `external_id` σε κάθε παραστατικό.** Είναι μοναδικό, οπότε μια δεύτερη προσπάθεια μετά
  από timeout δεν κόβει ποτέ το ίδιο παραστατικό δύο φορές.

Το πιστωτικό τιμολόγιο (5.1) πρέπει να έχει το ίδιο ΑΦΜ πελάτη με το τιμολόγιο που πιστώνει.

## Ποιος χαρακτηρισμός ταιριάζει σε μένα;

Τα `classification_category` και `classification_type` λένε στην ΑΑΔΕ τι είδους έσοδο είναι. Εδώ θα βρεις
συνηθισμένες τιμές. Την τελική απόφαση για την επιχείρησή σου την παίρνει ο λογιστής σου. Τα υπόλοιπα είναι
στον [οδηγό τύπων παραστατικών και χαρακτηρισμών](https://wrapp.ai/el/resources/poio-parastatiko-kai-xaraktirismos-mydata).

## Έλεγξε τα JSON με το τρέχον spec

```bash
python3 tools/check_payloads.py
```

Κατεβάζει το τρέχον OpenAPI spec, ελέγχει όνομα, τύπο και επιτρεπτές τιμές κάθε πεδίου στο `payloads/` και
στο `flows/`, και αθροίζει τα σύνολα. Δεν στέλνει τίποτα στο API.

## Σύνδεσμοι

- Τεκμηρίωση API: [web](https://wrapp.ai/api/documentation), [Markdown](https://wrapp.ai/api/documentation.md)
- OpenAPI spec, για Postman, code generators και AI agents: [openapi.json](https://wrapp.ai/openapi.json)
- Φτιάχνεις λογισμικό που οι πελάτες του θα εκδίδουν μέσω Wrapp; [Partners API](https://wrapp.ai/api/partnersonboarding)
- Ζωντανή διαθεσιμότητα του API: [status.wrapp.ai](https://status.wrapp.ai/el/)
- Δουλεύεις με AI agent; Δώσε του το [AGENTS.md](AGENTS.md)

Για ερωτήσεις ή για μια περίπτωση που λείπει: support@wrapp.ai ή η [φόρμα επικοινωνίας](https://wrapp.ai/el/contact).
