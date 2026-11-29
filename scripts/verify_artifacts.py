"""Verify size and SHA-256 integrity of challenge input artifacts."""

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "results" / "artifact_manifest.json"


def sha256_file(path):
    """Compute hex SHA-256 digest of a file in 64 KiB chunks."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main():
    """Verify all entries in artifact_manifest.json against files on disk."""
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    artifacts = manifest.get("artifacts", [])
    total = len(artifacts)
    passed = 0

    for entry in artifacts:
        rel_path = entry["path"]
        expected_size = entry["size_bytes"]
        expected_sha256 = entry["sha256"]
        target = ROOT / rel_path

        if not target.is_file():
            print(f"FAIL  {rel_path} (missing)")
            continue

        actual_size = target.stat().st_size
        actual_sha256 = sha256_file(target)
        if actual_size == expected_size and actual_sha256 == expected_sha256:
            print(f"PASS  {rel_path} ({actual_size} bytes, sha256={actual_sha256})")
            passed += 1
        else:
            print(
                f"FAIL  {rel_path} (size={actual_size}/{expected_size}, "
                f"sha256={actual_sha256})"
            )

    print(f"{passed}/{total} artifacts verified")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
