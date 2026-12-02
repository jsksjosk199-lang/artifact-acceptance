"""Reproduce the v0.1.0 Skill release audit using public GitHub assets."""

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
CONTRACT = HERE / "acceptance.json"
CHECKER = HERE.parents[1] / "skills/artifact-acceptance/scripts/artifact_acceptance.py"
OWNER = "jsksjosk199-lang"
TAG = "v0.1.0"
MUTATED = "artifact-acceptance-skill.zip"


def download(folder, entry):
    filename = entry["path"]
    repository = filename.removesuffix("-skill.zip")
    url = f"https://github.com/{OWNER}/{repository}/releases/download/{TAG}/{filename}"
    published_size = entry["min_bytes"]
    request = Request(url, headers={"User-Agent": "artifact-acceptance-release-replay", "Cache-Control": "no-cache"})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=15) as response:
                archive = response.read(published_size + 1)
            break
        except (URLError, TimeoutError) as error:
            transient = not isinstance(error, HTTPError) or error.code in {500, 502, 503, 504}
            if not transient or attempt == 2:
                raise RuntimeError(f"Could not download {filename}: {error}") from error
            sleep(2 ** attempt)
    if len(archive) != published_size:
        raise RuntimeError(f"{filename}: download differs from the published size")
    (folder / filename).write_bytes(archive)


def run_check(folder, expected_findings):
    result = subprocess.run(
        [sys.executable, str(CHECKER), str(folder), str(CONTRACT), "--format", "json"],
        capture_output=True, text=True, encoding="utf-8", check=False, timeout=30,
    )
    wanted = int(bool(expected_findings))
    if result.returncode != wanted:
        raise RuntimeError(f"Expected checker exit {wanted}, got {result.returncode}.\n{result.stderr}{result.stdout}")
    receipt = json.loads(result.stdout)
    findings = {row["path"]: row["findings"] for row in receipt["files"] if row["status"] != "passed"}
    if receipt["passed"] != (wanted == 0) or findings != expected_findings:
        raise RuntimeError(f"Unexpected findings: {findings!r}")
    return receipt


def main():
    entries = json.loads(CONTRACT.read_text(encoding="utf-8"))["files"]
    with TemporaryDirectory(prefix="skill-release-audit-") as temporary:
        folder = Path(temporary)
        with ThreadPoolExecutor(max_workers=4) as pool:
            downloads = [pool.submit(download, folder, entry) for entry in entries]
            for task in downloads:
                task.result()

        receipt = run_check(folder, {})
        if [row["path"] for row in receipt["files"]] != [entry["path"] for entry in entries]:
            raise RuntimeError("The receipt must cover every expected archive in contract order")
        print(f"PASS  {len(receipt['files'])}/{len(entries)} public release archives match.")
        path = folder / MUTATED
        original = path.read_bytes()

        path.unlink()
        run_check(folder, {MUTATED: ["required file is missing"]})
        print(f"PASS  A missing {MUTATED} was rejected.")

        path.write_bytes(bytes([original[0] ^ 1]) + original[1:])
        run_check(folder, {MUTATED: ["SHA-256 differs from the contract"]})
        print(f"PASS  A same-size, one-byte change to {MUTATED} was rejected.")


if __name__ == "__main__":
    main()
