# Your first handoff check

You expect a report bundle with an order export, a summary, and an optional appendix. Start with the files you agreed to receive. Keep the contract independent of the delivered directory so a missing file still appears in the check.

If you want to start without writing a contract, [download the browser practice bundle](https://jsksjosk199-lang.github.io/artifact-acceptance/artifact-acceptance-practice.zip) and follow its `START-HERE.md`.

## Create a contract

In the [starter contract builder](https://jsksjosk199-lang.github.io/artifact-acceptance/contract.html), enter `orders.csv` and `summary.json` as required paths and `appendix.pdf` as optional. Download `acceptance.json` to the repository root. All path entry happens in the browser. The starter contract records file presence. Add column names or field names by editing the JSON using the [contract reference](../skills/artifact-acceptance/references/contract.md).

## Check the folder

Run this from the repository root to try a matching synthetic delivery:

```sh
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/github-actions/fixtures/ready acceptance.json --format json > receipt.json
```

The bundled delivery passes with the optional appendix absent. Replace `examples/github-actions/fixtures/ready` with your own directory when ready. On Windows PowerShell 5, replace the redirect with `| Out-File -Encoding utf8 receipt.json`.

## Read the result

Select `receipt.json` in the [receipt viewer](https://jsksjosk199-lang.github.io/artifact-acceptance/). The browser renders it locally. Keep a passing receipt separately if you need to [verify an exact transfer](../README.md#verify-a-download). For an automated gate, copy the [GitHub Actions example](github-actions/README.md).
