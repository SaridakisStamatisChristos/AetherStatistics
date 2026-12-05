"""Record actual platform wheel notices and native components, without legal overclaims."""
import argparse
import hashlib
import json
import platform
import zipfile
from email import policy
from email.parser import BytesParser
from pathlib import Path, PurePosixPath

from packaging.utils import canonicalize_name


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--wheelhouse", required=True, type=Path)
    args = parser.parse_args()
    output = Path("evidence/runs/platform-licenses")
    output.mkdir(parents=True, exist_ok=True)
    records = []
    for wheel in sorted(args.wheelhouse.glob("*.whl")):
        with zipfile.ZipFile(wheel) as archive:
            members = archive.namelist()
            metadata_name = next(n for n in members if n.endswith(".dist-info/METADATA"))
            metadata = BytesParser(policy=policy.default).parsebytes(archive.read(metadata_name))
            name = canonicalize_name(str(metadata["Name"]))
            if name == "aetherstatistics":
                continue
            notices = []
            for entry in members:
                member = PurePosixPath(entry)
                if entry.endswith("/") or not (
                    any(part.lower() == "licenses" for part in member.parts)
                    or member.name.lower().startswith(("license", "copying", "notice"))
                ):
                    continue
                payload = archive.read(entry)
                if not payload:
                    continue
                digest = hashlib.sha256(payload).hexdigest()
                target = output / (digest + ".txt")
                target.write_bytes(payload)
                notices.append({"wheel_path": entry, "sha256": digest, "artifact": target.name})
            native = [n for n in members if not n.endswith("/") and
                      (n.lower().endswith((".dll", ".pyd", ".dylib", ".so")) or ".so." in n.lower())]
            records.append({"package": name, "version": str(metadata["Version"]), "wheel": wheel.name,
                            "wheel_sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
                            "license_expression": str(metadata["License-Expression"]) if metadata.get("License-Expression") else None,
                            "license": str(metadata["License"]) if metadata.get("License") else None,
                            "declared_license_files": [str(v) for v in metadata.get_all("License-File", [])],
                            "notices": notices, "native_components": native,
                            "review_required": not notices or not (
                                metadata.get("License-Expression") or metadata.get("License"))})
    assert records, "Runtime wheelhouse was empty"
    (output / "inventory.json").write_text(json.dumps({
        "platform": platform.platform(), "python": platform.python_version(),
        "review_status": "Collected for reconciliation; not a legal certification",
        "packages": records}, indent=2), encoding="utf-8")
    print(f"Recorded {len(records)} actual platform wheels and embedded notices")


if __name__ == "__main__":
    main()
