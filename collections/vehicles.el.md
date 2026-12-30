# Οχήματα: το ψηφιακό πελατολόγιο

[English](vehicles.md) · [Όλα τα παραδείγματα](../README.el.md)

Για ενοικιάσεις οχημάτων, πάρκινγκ και πλυντήρια. Τα συνεργεία χρησιμοποιούν τις ίδιες κλήσεις.

Το `python/call.py` κάνει κάθε κλήση. **Εδώ δεν υπάρχει πρόχειρο**: κάθε POST φτάνει αμέσως στο myDATA. Στην
παραγωγή το script ζητά `--live`. Κάθε απάντηση έχει ένα `id`. Βάλε το εκεί που το επόμενο path γράφει `<id>`.

```bash
python3 python/call.py POST /digital_clienteles flows/digital-clientele/rental-1-open.json --var plate=ΙΚΤ1234
```

| Βήμα | Κλήση | Ενοικίαση | Πάρκινγκ, πλυντήριο |
|---|---|---|---|
| 1. Το όχημα μπαίνει ή παραδίδεται | `POST /digital_clienteles` | [rental-1](../flows/digital-clientele/rental-1-open.json) | [parking-1](../flows/digital-clientele/parking-1-open.json) |
| 2. Η υπηρεσία ολοκληρώνεται | `POST /digital_clienteles/<id>` | [rental-2](../flows/digital-clientele/rental-2-complete.json) | [parking-2](../flows/digital-clientele/parking-2-complete.json) |
| 3. Συνδέεις την απόδειξη, όπως η 02 | `POST /digital_clienteles/<id>/correlate_by_mark` | [rental-3](../flows/digital-clientele/rental-3-link-receipt.json) | το ίδιο JSON |

[Πώς λειτουργεί το ψηφιακό πελατολόγιο](https://wrapp.ai/el/resources/pos-leitourgei-to-psifiako-pelatologio).

Στήσε πρώτα τον δοκιμαστικό σου λογαριασμό: [βήματα 1 και 2](../README.el.md).
