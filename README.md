# Artifact Acceptance

**Give every multi-file AI handoff a receipt you can rerun.**

An agent says a report bundle is ready. Its spreadsheet lacks a promised column, its summary omits a required field, and the appendix never arrived. Write those acceptance criteria once. Run the same check before transfer and after download.

[简体中文](README.zh-CN.md)

[Try the live demo](https://jsksjosk199-lang.github.io/artifact-acceptance/) · [Create a starter contract](https://jsksjosk199-lang.github.io/artifact-acceptance/contract.html) · [Browse all ten Skills](https://jsksjosk199-lang.github.io/artifact-acceptance/skills.html)

![Actual demo showing a passed file and a changed SHA-256 on the same contract](examples/receipt-demo.png)

[Try the guided transfer check](https://jsksjosk199-lang.github.io/artifact-acceptance/transfer.html) to create a SHA-256 receipt and compare an unchanged transfer with a changed CSV. It runs on the bundled synthetic files in your browser.

[Check your own folder in the browser](https://jsksjosk199-lang.github.io/artifact-acceptance/check.html) without installing the Skill. It checks presence, minimum size, and SHA-256 from a contract and downloads a JSON receipt. The browser keeps files on your device. Use the CLI for CSV columns, JSON keys, transfer receipts, symbolic link checks, or files over 64 MiB.

## Try it

To start with the browser, [download the practice bundle](https://jsksjosk199-lang.github.io/artifact-acceptance/artifact-acceptance-practice.zip), unzip it, and open the included `START-HERE.md`. The same CSV size and headers can pass a presence check even after a value changed. The bundle shows how a fixed SHA-256 catches that change.

Requires Python 3.10 or later. Run from the repository root.

```shell
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/contract.json
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/broken-contract.json --format json
```

The first run passes with an optional appendix absent. The second exits 1 with a missing CSV column, a missing top-level JSON key, and a missing required appendix. Use the JSON receipt in a handoff or a CI gate.

For your own bundle, follow the [first handoff walkthrough](examples/first-handoff.md) to turn an expected file list into a local check and a receipt.

See the [real release audit](examples/release-batch/README.md) to verify ten public Skill ZIPs with a single contract and replay two failed handoffs.

## Try it in CI

Check your delivery after generating it and before uploading it. Add this step after checkout and Python 3.10+ setup.

```yaml
- name: Verify delivery
  id: acceptance
  uses: jsksjosk199-lang/artifact-acceptance@v0.2.0
  with:
    delivery: dist
    contract: acceptance.json
```

Findings fail the check by default. Later steps can read the JSON file at `${{ steps.acceptance.outputs.receipt-path }}`. Add `reference-receipt` to verify a transfer against a prior trusted receipt.

The [complete workflow example](examples/github-actions/README.md) includes setup, two small fixtures, and the action outputs. The [contract reference](skills/artifact-acceptance/references/contract.md) shows how to describe your own deliverable.

## Open a receipt

Try the [live receipt viewer](https://jsksjosk199-lang.github.io/artifact-acceptance/) with the synthetic demo or the JSON receipt from your own check. The browser reads the file locally and shows each finding beside its file. For offline use, download the [offline demo ZIP](https://github.com/jsksjosk199-lang/artifact-acceptance/releases/download/v0.3.0/artifact-acceptance-offline-demo.zip) or open [the copy in this repository](examples/receipt-viewer/index.html).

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

## Related checks

- [Release Docs Check](https://github.com/jsksjosk199-lang/release-docs-check) — Find broken Markdown links and images in the Git revision you plan to ship.
- [Figure Crosscheck](https://github.com/jsksjosk199-lang/figure-crosscheck) — Compare figures in a Markdown report with the values in its source CSV.

[Report a problem or request a workflow](https://github.com/jsksjosk199-lang/artifact-acceptance/issues/new/choose) using a small synthetic example.

```shell
python -m unittest discover -s tests -v
```
