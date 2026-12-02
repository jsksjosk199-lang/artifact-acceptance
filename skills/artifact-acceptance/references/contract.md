# Contract format

Use UTF-8 JSON with this structure.

```json
{
  "schema": "artifact-acceptance/v1",
  "files": [
    {"path": "results/table.csv", "min_bytes": 20, "csv_columns": ["id", "amount"]},
    {"path": "summary.json", "json_keys": ["project", "status"]},
    {"path": "appendix.pdf", "optional": true}
  ]
}
```

Paths use forward slashes and exact case. Each entry may include `optional`, `min_bytes`, and a lowercase hexadecimal `sha256` from a trusted copy. A CSV rule lists required UTF-8 comma-delimited headers. A JSON rule lists required top-level keys. A present optional file must satisfy all its rules.

The checker permits files outside the contract. Linked paths are rejected. Review each entry's `status`, `findings`, and any observed hash in JSON output.

To verify a transfer, generate a passing JSON receipt at the sender and keep or send that receipt through a trusted channel. On the recipient side, use the same contract and add `--against <receipt.json>`. The checker compares bytes and optional file presence for listed paths. The receipt can detect a byte difference when independently trusted. It carries no signature or proof of origin.
