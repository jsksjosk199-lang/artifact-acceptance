# Artifact Acceptance

**Give every multi-file AI handoff a receipt you can rerun.**

An agent says a report bundle is ready. Its spreadsheet lacks a promised column, its summary omits a required field, and the appendix never arrived. Write those acceptance criteria once. Run the same check before transfer and after download.

[简体中文](README.zh-CN.md)

![Actual demo showing a passed file and a changed SHA-256 on the same contract](examples/receipt-demo.png)

## Try it

Requires Python 3.10 or later. Run from the repository root.

```shell
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/contract.json
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/broken-contract.json --format json
```

The first run passes with an optional appendix absent. The second exits 1 with a missing CSV column, a missing top-level JSON key, and a missing required appendix. Use the JSON receipt in a handoff or a CI gate.

## Try it in CI

- Start with the [GitHub Actions example](examples/github-actions/README.md) to check a three-file delivery before upload.
- Run both fixtures to see a passing bundle and a rejected CSV header change.
- [Report a problem or request a workflow](https://github.com/jsksjosk199-lang/artifact-acceptance/issues/new/choose) using a small synthetic example.

## Verify a download

```shell
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/contract.json --format json > receipt.json
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/transferred examples/contract.json --against receipt.json
```

The downloaded CSV still satisfies the header and size rules. The second run exits 1 because its bytes differ from the source-side receipt. Keep the receipt through a trusted channel when you verify a real transfer.

In Windows PowerShell 5, use `| Out-File -Encoding utf8 receipt.json` in place of the first command's redirect.

## Use it with an agent

Install it in your current project with the [Skills CLI](https://github.com/vercel-labs/skills):

```shell
npx skills add jsksjosk199-lang/artifact-acceptance --skill artifact-acceptance
```

You can also copy `skills/artifact-acceptance/` into a skills directory your client loads, such as `.agents/skills/` in a Codex project. Give the agent the delivery folder and the original acceptance criteria. For example, ask “Check this delivery against the agreed file list and return the exact failing paths.”

See the [contract format](skills/artifact-acceptance/references/contract.md). Exit 0 means the contract passed, 1 means a file rule failed, and 2 means the checker could not load the contract or root. The checker works offline, reads the package without modifying it, and covers only the paths and rules listed in the contract. A valid receipt still calls for visual or semantic review where the handoff requires it.

```shell
python -m unittest discover -s tests -v
```
