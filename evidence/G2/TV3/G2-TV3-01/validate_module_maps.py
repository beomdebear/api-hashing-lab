"""Verify the checked-in module maps and their CSV projection."""
import csv
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def load_maps():
    for filename in ("module-map.json", "P1-module-map.json"):
        yield json.loads((HERE / filename).read_text(encoding="utf-8"))


def verify_evidence(commit, path):
    subprocess.run(
        ["git", "-C", str(HERE), "cat-file", "-e", f"{commit}:{path}"],
        check=True,
    )


def main():
    maps = list(load_maps())
    if maps[0].keys() != maps[1].keys():
        raise ValueError("Module maps use different session fields")
    expected = []
    for session in maps:
        addresses = session.pop("api_addresses")
        if session["source"] != "x64dbg" or session["verification_status"] != "observed":
            raise ValueError("Unexpected module provenance")
        if session["memory_snapshot_status"] != "not_measured":
            raise ValueError("Unexpected snapshot status")
        verify_evidence(session["source_commit"], session["evidence_source"])
        if session["dll_version"] != "missing":
            verify_evidence(session["dll_version_evidence_commit"], session["dll_version_evidence_path"])
        for item in addresses:
            if int(item["returned_address"], 16) - int(session["module_base"], 16) != int(item["rva"], 16):
                raise ValueError(f"RVA mismatch for {item['api']}")
            verify_evidence(session["source_commit"], item["api_evidence_path"])
            call_status = item["indirect_call_verified"]
            if call_status not in {"true", "false", "not_verified"}:
                raise ValueError(f"Unexpected call status: {call_status}")
            if call_status == "true":
                verify_evidence(session["source_commit"], item["call_evidence_path"])
            expected.append({key: str(value) for key, value in (session | item).items()})
    with (HERE / "module-rva-comparison.csv").open(encoding="utf-8", newline="") as stream:
        if list(csv.DictReader(stream, strict=True)) != expected:
            raise ValueError("CSV differs from the JSON projection")
    print(f"Verified {len(expected)} module/API rows")


if __name__ == "__main__":
    main()
