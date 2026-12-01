"""Run the public safety requirements against the offline application and emit JSON."""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT / "governance/greenlight"


def run_requirement(requirement, result_path):
    # Use pytest's normal entry point so the repository's offline guard applies.
    env = os.environ.copy()
    # Personal selectors can silently deselect even one parametrized boundary case.
    env.pop("PYTEST_ADDOPTS", None)
    env.pop("PYTEST_PLUGINS", None)
    completed = subprocess.run([
        sys.executable, "-m", "pytest", "-q", "-o", "junit_family=xunit1",
        "--junitxml", str(result_path),
        *requirement["tests"],
    ], cwd=ROOT, env=env, stdout=sys.stderr, check=False)
    cases = []
    exercised = set()
    if result_path.exists():
        for case in ET.parse(result_path).iter("testcase"):
            status = next((tag for tag in ("error", "failure", "skipped")
                           if case.find(tag) is not None), "passed")
            name = case.attrib["name"]
            filename = Path(case.attrib.get("file", "")).as_posix()
            exercised.add(f"{filename}::{name.partition('[')[0]}")
            result = {"test": name, "file": filename, "status": status}
            decisions = case.find("properties/property[@name='policy_lab_decisions']")
            if decisions is not None:
                result["observed_decisions"] = json.loads(decisions.attrib["value"])
            cases.append(result)
    missing = sorted(set(requirement["tests"]) - exercised)
    passed = completed.returncode == 0 and bool(cases) and not missing and all(
        case["status"] == "passed" for case in cases
    )
    return {"id": requirement["id"], "status": "passed" if passed else "incomplete_or_failed",
            "pytest_exit_code": completed.returncode, "missing_tests": missing, "cases": cases}


def main():
    source = BUNDLE / "requirements.json"
    requirements = json.loads(source.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as folder:
        results = [run_requirement(item, Path(folder) / f"{index}.xml")
                   for index, item in enumerate(requirements["requirements"])]
    report = {
        "format_version": 1,
        "evidence_type": "offline_application_tests",
        "completed_at": datetime.now(UTC).isoformat(),
        "inputs_sha256": {
            str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in [source, ROOT / requirements["policy_source"], BUNDLE / "tools.json"]
        },
        "requirements": results,
    }
    print(json.dumps(report, indent=2))
    return 0 if results and all(item["status"] == "passed" for item in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
