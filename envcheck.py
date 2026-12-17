#!/usr/bin/env python3
"""Check a .env file against a .env.example template."""

import argparse
import sys
from pathlib import Path


def parse_env_file(path: Path) -> dict[str, str]:
    """Parse a .env file into a dictionary of KEY -> VALUE."""
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    entries: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, _, value = stripped.partition("=")
        key = key.strip()
        # Strip inline comments only if value isn't quoted
        value = value.strip()
        if value and value[0] not in ('"', "'") and " #" in value:
            value = value.split(" #", 1)[0].strip()
        entries[key] = value
    return entries


def check_env(env_path: Path, example_path: Path) -> dict[str, list[str]]:
    """Compare env_path against example_path and return findings."""
    example = parse_env_file(example_path)
    actual = parse_env_file(env_path)

    missing = sorted(key for key in example if key not in actual)
    empty = sorted(
        key for key in example if key in actual and actual[key].strip('"\'') == ""
    )
    extra = sorted(key for key in actual if key not in example)

    return {"missing": missing, "empty": empty, "extra": extra}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate a .env file against .env.example."
    )
    parser.add_argument(
        "--env", default=".env", type=Path, help="Path to your .env file (default: .env)"
    )
    parser.add_argument(
        "--example",
        default=".env.example",
        type=Path,
        help="Path to your .env.example file (default: .env.example)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Treat empty values and extra keys as errors (non-zero exit code).",
    )
    args = parser.parse_args(argv)

    try:
        results = check_env(args.env, args.example)
    except FileNotFoundError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if not any(results.values()):
        print(f"OK: {args.env} matches {args.example}.")
        return 0

    if results["missing"]:
        print("Missing keys (in example, not in .env):")
        for key in results["missing"]:
            print(f"  - {key}")

    if results["empty"]:
        print("Empty keys (present in .env, but no value):")
        for key in results["empty"]:
            print(f"  - {key}")

    if results["extra"]:
        print("Extra keys (in .env, not in example):")
        for key in results["extra"]:
            print(f"  - {key}")

    if results["missing"] or (args.strict and (results["empty"] or results["extra"])):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
