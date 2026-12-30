# Vehicles: the digital clientele (ψηφιακό πελατολόγιο)

[Ελληνικά](vehicles.el.md) · [All examples](../README.md)

For vehicle rentals, parking and car washes. Garages use the same calls.

`python/call.py` makes each call. **There is no draft here**: every POST reaches myDATA at once. On production
the script asks for `--live`. Every answer carries an `id`. Put it where the next path says `<id>`.

```bash
python3 python/call.py POST /digital_clienteles flows/digital-clientele/rental-1-open.json --var plate=ΙΚΤ1234
```

| Step | Call | Rental | Parking, car wash |
|---|---|---|---|
| 1. The vehicle comes in or goes out | `POST /digital_clienteles` | [rental-1](../flows/digital-clientele/rental-1-open.json) | [parking-1](../flows/digital-clientele/parking-1-open.json) |
| 2. The service ends | `POST /digital_clienteles/<id>` | [rental-2](../flows/digital-clientele/rental-2-complete.json) | [parking-2](../flows/digital-clientele/parking-2-complete.json) |
| 3. Link the receipt, such as payload 02 | `POST /digital_clienteles/<id>/correlate_by_mark` | [rental-3](../flows/digital-clientele/rental-3-link-receipt.json) | the same body |

[How the digital clientele works](https://wrapp.ai/en/resources/how-digital-clientele-works).

Set up your test account first: [steps 1 and 2](../README.md).
