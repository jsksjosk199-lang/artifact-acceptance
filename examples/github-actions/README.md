# Check a delivery bundle in GitHub Actions

Use this example to make CI catch a renamed CSV column. The three-file contract expects `orders.csv` with `order_id` and `quantity`, `summary.json` with `batch_id` and `orders`, and a populated `delivery-notes.txt`. The broken bundle only changes `quantity` to `qty`.

The workflow uses the versioned Artifact Acceptance action. Run the two fixtures locally before copying the workflow.

## Run it locally

From the example directory in this workspace, run the actual checker from this repository. Use Python 3.10 or later.

```sh
python ../../skills/artifact-acceptance/scripts/artifact_acceptance.py fixtures/ready contract.json
python ../../skills/artifact-acceptance/scripts/artifact_acceptance.py fixtures/broken contract.json
```

The first command exits `0` and passes all three files. The second exits `1` and prints `missing CSV columns: quantity` for `orders.csv`. After copying this example elsewhere, substitute the path to the checker in your local source checkout.

## Turn it on in a repository

1. Copy [the workflow](verify-delivery.yml) to `.github/workflows/` in a test repository. Copy [the contract](contract.json) and the `fixtures/` folder to that repository’s root.
2. Push to `main` to exercise the `ready` bundle. From the repository's Actions tab, run **Verify delivery bundle** manually with `broken` selected to see the expected failed check.
3. For a real workflow, replace the fixture path with the directory your build writes. Run the gate after generating that directory and before uploading the files. Adjust the contract to the agreed paths and checks.

The sample verifies the CSV header, required JSON keys, and minimum notes file size. The meaning of the two orders and the accuracy of their count call for separate checks.

## Inputs and outputs

Use Python 3.10 or later in the runner. Provide a delivery directory and the contract JSON as the `delivery` and `contract` inputs. Paths are relative to the calling workspace unless absolute. Set `reference-receipt` to a trusted prior passing receipt if you need to compare two transfers.

The action returns `status` (`passed`, `findings`, or `error`) and `exit-code` (`0`, `1`, or `2`). A completed check writes a JSON receipt to the runner's temporary directory and returns its absolute path as `receipt-path`. GitHub cleans up the runner after the job. Add an upload step if you need to keep receipts and can share their filenames, finding details, and file digests with readers of that job's artifacts.

The default policy fails the step on findings. Set `fail-on-findings: 'false'` to keep a workflow green for exit 1 while you pilot the check. Input errors always fail the step.
