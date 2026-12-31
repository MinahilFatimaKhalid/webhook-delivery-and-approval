# Webhook Delivery and Approval

A local Python 3.11+ CLI for rehearsing webhook delivery and manual approval with synthetic fixtures. SQLite persists event IDs and rejects a second payload with the same ID. It never sends HTTP requests or triggers downstream actions.

```sh
python ledger.py --db demo.db receive sample sample.json
python ledger.py --db demo.db receive sample sample.json
python ledger.py --db demo.db approve sample
python ledger.py --db demo.db list
```

Expect received, duplicate, approved, and one approved row. The approval is a local operator action and does not implement user authentication. Use synthetic data because payloads are stored in the local database. A future server adapter can connect this model to a workflow sandbox.

