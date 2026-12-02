---
name: artifact-acceptance
description: Verify a local delivery folder against an explicit file contract or a passing reference receipt. Check required artifacts, minimum bytes, SHA-256, CSV headers, and JSON keys before handing off a multi-file result or verifying a transfer.
---

# Artifact acceptance

1. Identify the delivery root and the requirements already stated for the handoff. Map each requirement to an exact relative path. Leave optional artifacts optional. Use a trusted expected digest only when the user provides one or there is a prior approved copy.
2. Load [the contract format](references/contract.md) when a contract needs creation or interpretation. Keep the contract and any report alongside the delivery unless the requested package explicitly includes them.
3. Resolve `scripts/artifact_acceptance.py` from this skill's folder. Run `python <script> <delivery-folder> <contract.json> --format json`. To verify an exact transfer against a trusted source-side receipt, add `--against <receipt.json>`. Exit 1 identifies failed file rules and exit 2 identifies unusable input.
4. Report each failed path with its finding. Preserve optional absences in the receipt. If requirements are discretionary or require visual inspection or application behavior, report their separate validation and state which checks remain pending.

The script is read-only and prints a receipt with a SHA-256 for every readable delivered file. A matching hash confirms bytes when compared with a trusted digest. CSV checks cover the header. JSON checks cover top-level key presence.
