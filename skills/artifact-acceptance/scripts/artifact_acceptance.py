#!/usr/bin/env python3
"""Verify a local delivery folder against an explicit file contract."""

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path, PurePosixPath

SCHEMA = "artifact-acceptance/v1"
RULES = {"path", "optional", "min_bytes", "sha256", "csv_columns", "json_keys"}
HASH = re.compile(r"[0-9a-f]{64}")


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def read_json(path):
    with path.open(encoding="utf-8-sig") as stream:
        return json.load(stream, object_pairs_hook=unique_object, parse_constant=reject_constant)


def portable_path(value):
    if (
        not isinstance(value, str)
        or not value
        or re.search(r'[<>:"\\|?*\x00-\x1f]', value)
        or value.startswith("/")
    ):
        raise ValueError(f"expected a relative portable path, got {value!r}")
    for component in value.split("/"):
        if not component or component.strip() != component or component.endswith("."):
            raise ValueError(f"invalid component in path {value!r}")
        base = component.split(".")[0].upper()
        if base in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(COM|LPT)[1-9¹²³]", base):
            raise ValueError(f"reserved component in path {value!r}")
    return PurePosixPath(value)


def load_contract(path):
    doc = read_json(path)
    if not isinstance(doc, dict) or set(doc) != {"schema", "files"} or doc["schema"] != SCHEMA:
        raise ValueError(f"expected a {SCHEMA} contract")
    if not isinstance(doc["files"], list) or not doc["files"]:
        raise ValueError("contract files must be a nonempty array")
    seen = set()
    for rule in doc["files"]:
        if not isinstance(rule, dict) or "path" not in rule or rule.keys() - RULES:
            raise ValueError(f"invalid file rule: {rule!r}")
        relative = portable_path(rule["path"])
        folded = str(relative).casefold()
        if folded in seen:
            raise ValueError(f"duplicate path ignoring case: {relative}")
        seen.add(folded)
        minimum = rule.get("min_bytes", 0)
        if type(rule.get("optional", False)) is not bool or type(minimum) is not int or minimum < 0:
            raise ValueError(f"invalid optional or min_bytes for {relative}")
        if "sha256" in rule and (
            not isinstance(rule["sha256"], str) or not HASH.fullmatch(rule["sha256"])
        ):
            raise ValueError(f"invalid SHA-256 for {relative}")
        for name in ("csv_columns", "json_keys"):
            if name not in rule:
                continue
            values = rule[name]
            if (
                not isinstance(values, list)
                or not values
                or any(not isinstance(item, str) or not item for item in values)
                or len(values) != len(set(values))
            ):
                raise ValueError(f"{relative}: {name} must contain unique nonempty strings")
        if "csv_columns" in rule and "json_keys" in rule:
            raise ValueError(f"{relative}: choose one structured check per file")
    return doc["files"]


def digest(path):
    hasher = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(chunk)
            hasher.update(chunk)
    return size, hasher.hexdigest()


def lookup(root, relative):
    candidate = root
    for component in relative.parts:
        if not candidate.is_dir():
            raise ValueError(f"parent {candidate.name!r} is not a directory")
        names = {entry.name for entry in candidate.iterdir()}
        matches = [name for name in names if name.casefold() == component.casefold()]
        if len(matches) > 1 or (matches and component not in names):
            raise ValueError(f"case mismatch or ambiguity at {component!r}")
        if component not in names:
            return None
        candidate = candidate / component
        if candidate.is_symlink() or candidate.resolve() != candidate:
            raise ValueError(f"linked path component {component!r}")
    if not candidate.is_file():
        raise ValueError("expected a regular file")
    return candidate


def inspect_file(root, rule):
    name = rule["path"]
    result = {"path": name, "status": "passed", "findings": []}
    findings = result["findings"]
    try:
        path = lookup(root, portable_path(name))
        if path is None:
            if rule.get("optional", False):
                result["status"] = "absent_optional"
                return result
            findings.append("required file is missing")
        else:
            size, sha = digest(path)
            result.update(bytes=size, sha256=sha)
            if size < rule.get("min_bytes", 0):
                findings.append(f"size {size} is below {rule['min_bytes']} bytes")
            if "sha256" in rule and sha != rule["sha256"]:
                findings.append("SHA-256 differs from the contract")
            if "csv_columns" in rule:
                with path.open(encoding="utf-8-sig", newline="") as stream:
                    columns = next(csv.reader(stream, strict=True), [])
                missing = sorted(set(rule["csv_columns"]) - set(columns))
                if len(columns) != len(set(columns)):
                    findings.append("duplicate CSV header names")
                if missing:
                    findings.append(f"missing CSV columns: {', '.join(missing)}")
            if "json_keys" in rule:
                obj = read_json(path)
                if isinstance(obj, dict):
                    missing = sorted(set(rule["json_keys"]) - obj.keys())
                    if missing:
                        findings.append(f"missing JSON keys: {', '.join(missing)}")
                else:
                    findings.append("expected a top-level JSON object")
    except (OSError, ValueError, csv.Error) as exc:
        findings.append(str(exc))
    if findings:
        result["status"] = "failed"
    return result


def contract_fingerprint(rules):
    ordered = sorted(rules, key=lambda rule: rule["path"])
    body = json.dumps(ordered, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def reference_files(path, rules, fingerprint):
    receipt = read_json(path)
    if (
        not isinstance(receipt, dict)
        or receipt.get("schema") != SCHEMA
        or receipt.get("passed") is not True
        or receipt.get("contractSha256") != fingerprint
        or not isinstance(receipt.get("files"), list)
    ):
        raise ValueError("reference must be a passing receipt for this contract")
    by_name = {rule["path"]: rule for rule in rules}
    reference = {}
    for item in receipt["files"]:
        if not isinstance(item, dict):
            raise ValueError("invalid file in reference receipt")
        name = item.get("path")
        if not isinstance(name, str) or name not in by_name or name in reference or item.get("findings") != []:
            raise ValueError(f"invalid file in reference receipt: {name!r}")
        if item.get("status") == "absent_optional" and by_name[name].get("optional", False):
            reference[name] = None
            continue
        sha = item.get("sha256")
        if item.get("status") != "passed" or not isinstance(sha, str) or not HASH.fullmatch(sha):
            raise ValueError(f"invalid hash or status in reference receipt: {name!r}")
        reference[name] = sha
    if reference.keys() != by_name.keys():
        raise ValueError("reference receipt does not cover all contract paths")
    return reference


def compare_reference(files, reference):
    for item in files:
        if item["status"] == "failed":
            continue
        expected = reference[item["path"]]
        actual = item.get("sha256")
        if actual == expected:
            continue
        if expected is None:
            reason = "optional file was absent in the reference receipt"
        elif actual is None:
            reason = "optional file was present in the reference receipt"
        else:
            reason = "SHA-256 differs from the reference receipt"
        item["status"] = "failed"
        item["findings"].append(reason)


def check(root, contract, against=None):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("delivery root must be a directory")
    rules = load_contract(contract)
    fingerprint = contract_fingerprint(rules)
    reference = reference_files(against, rules, fingerprint) if against is not None else None
    files = [inspect_file(root, rule) for rule in rules]
    if reference is not None:
        compare_reference(files, reference)
    return {"schema": SCHEMA, "contractSha256": fingerprint, "referenceChecked": reference is not None,
            "passed": all(item["status"] != "failed" for item in files), "files": files}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="folder containing the delivered files")
    parser.add_argument("contract", type=Path, help="JSON contract")
    parser.add_argument("--against", type=Path, help="verify identity against a trusted prior passing JSON receipt")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        report = check(args.root, args.contract, args.against)
    except (OSError, ValueError) as exc:
        print(f"artifact-acceptance: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        for item in report["files"]:
            print(f"{item['status']:15} {item['path']}")
            for finding in item["findings"]:
                print(f"                {finding}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
