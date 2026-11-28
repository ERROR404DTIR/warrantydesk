<div align="center">

<img src="assets/flow.svg" alt="warrantydesk animated workflow" width="100%">

# WarrantyDesk

**Keep purchase dates, coverage windows and service notes in one searchable file.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Standard library](https://img.shields.io/badge/runtime-standard%20library-16A34A) ![MIT](https://img.shields.io/badge/license-MIT-8B5CF6)

</div>

Warranty paperwork is scattered across email, receipts and folders. WarrantyDesk stores the facts you enter and calculates coverage end dates so upcoming expirations are easier to review.

## Features

- Record item, vendor, purchase date and warranty duration.
- Calculate expiry dates with month-end handling.
- Show coverage expiring within a chosen number of days.
- Export upcoming expirations as a standard iCalendar file.

## Quick start

Python 3.10 or newer. No third-party packages are required.

```bash
python3 main.py add "Laptop" --vendor "Example Store" --purchased 2026-01-12 --months 24
python3 main.py list
python3 main.py due --within 60
python3 main.py calendar --within 90 --output warranties.ics
```

Run the built-in command reference with:

```bash
python3 main.py --help
```

## Verify

```bash
python3 main.py --self-test
python3 -m unittest discover -s tests -v
```

The tests use temporary files or databases and synthetic records. They do not modify your personal data.

## Data and privacy

All processing happens locally. The application does not send data to a remote service, collect telemetry or require an API key.

## Project layout

- main.py — application and built-in self-test.
- tests/test_main.py — automated core checks.
- assets/flow.svg — animated project workflow mark.
- LICENSE — MIT.

## Contributing

Bug reports should include the command, a small reproducible input and the observed output. Keep changes focused and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
