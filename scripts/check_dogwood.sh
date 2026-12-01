#!/usr/bin/env bash
# Offline candidate validation. Outputs belong in an ignored local results directory.
set -euo pipefail
cd "$(dirname "$0")/.."
dogwood_bin="${GREENLIGHT_DOGWOOD:-dogwood}"
if [[ -z "${GREENLIGHT_DOGWOOD:-}" && -x "$HOME/policy-builder-deps/bin/dogwood" ]]; then
  dogwood_bin="$HOME/policy-builder-deps/bin/dogwood"
fi
out=".steward/dogwood"
bundle="governance/greenlight"
if ! command -v "$dogwood_bin" >/dev/null; then
  echo "Dogwood CLI 1.1.0 is required. See governance/greenlight/README.md for AWS's installation steps." >&2
  exit 1
fi
version=$("$dogwood_bin" --version)
if [[ "${version##* }" != 1.1.0 ]]; then
  echo "Expected the AWS Greenlight 0.2.1 CLI pin dogwood 1.1.0, found $version" >&2
  exit 1
fi
python -m agent.greenlight --check
mkdir -p "$out"
run=$(mktemp -d "$out/run.XXXXXX")
echo "Saving local validation and finite replay to $run" >&2
# Stdout of each Dogwood step goes to files, so name the run directory on any failure.
trap 'status=$?; if (( status != 0 )); then echo "Dogwood check failed (exit $status). Inspect the saved outputs in $run" >&2; fi' EXIT
printf '%s\n' "$version" > "$run/version.txt"
if ! "$dogwood_bin" schema mcp --manifest "$bundle/tools.json" -o "$run/actions.cedarschema" 2> "$run/schema.stderr"; then
  cat "$run/schema.stderr" >&2
  exit 1
fi
"$dogwood_bin" validate "$bundle/candidate.dw" --policy-schema "$run/actions.cedarschema" --format json > "$run/validation.json"
# The Dogwood 1.1.0 validation JSON shape is unverified. Accept only a recognized clean result.
python - "$run/validation.json" <<'PY'
import json
import sys

path = sys.argv[1]


def fail(message):
    raise SystemExit(f"{message} Inspect {path}.")


try:
    with open(path, encoding="utf-8") as handle:
        report = json.load(handle)
except (OSError, ValueError) as exc:
    fail(f"Could not read the Dogwood validation JSON ({exc}).")
if not isinstance(report, dict):
    fail("Unrecognized Dogwood validation output: expected a JSON object.")

recognized = False
problems = []
for key in ("errors", "diagnostics"):
    if key not in report:
        continue
    recognized = True
    entries = report[key]
    if entries in (None, []):
        continue
    if not isinstance(entries, list):
        fail(f"Unrecognized Dogwood validation field {key!r}: expected a list.")
    for entry in entries:
        severity = None
        if isinstance(entry, dict):
            severity = entry.get("severity", entry.get("level"))
        # Every entry under "errors" counts. A diagnostic counts unless it names a non-error severity.
        if key == "errors" or severity is None or str(severity).lower() in {"error", "fatal"}:
            problems.append(entry)
if "valid" in report:
    recognized = True
    if report["valid"] is not True:
        problems.append({"valid": report["valid"]})
if "status" in report:
    recognized = True
    status = report["status"]
    if not isinstance(status, str) or status.lower() not in {"valid", "ok", "success", "passed", "pass"}:
        problems.append({"status": status})
if not recognized:
    fail("Unrecognized Dogwood validation output: no errors, diagnostics, valid or status field.")
if problems:
    fail(f"Dogwood validation reported {len(problems)} error(s) or a failing status.")
print("Dogwood validation reported no errors.")
PY
"$dogwood_bin" replay "$bundle/candidate.dw" --policy-schema "$run/actions.cedarschema" --trace "$bundle/dispatch.trace" --format json > "$run/replay.json"
python - "$run/replay.json" "$bundle/dispatch.trace" <<'PY'
import collections
import json
import re
import sys

report_path, trace_path = sys.argv[1], sys.argv[2]


def fail(message):
    raise SystemExit(f"{message} Inspect {report_path}.")


expected = {0: "deny", 1: "allow", 3: "deny", 4: "allow", 6: "allow", 86407: "deny"}
request_times, response_times = set(), set()
with open(trace_path, encoding="utf-8") as handle:
    for line in handle:
        match = re.match(r"@(\d+)\s", line)
        if not match:
            continue
        if "::response(" in line:
            response_times.add(int(match.group(1)))
        elif "::request(" in line:
            request_times.add(int(match.group(1)))
if request_times != set(expected):
    raise SystemExit(f"{trace_path} request timestamps {sorted(request_times)} differ from the expected decisions.")

with open(report_path, encoding="utf-8") as handle:
    report = json.load(handle)
by_time = collections.defaultdict(list)
for row in report["verdicts"]:
    by_time[row["timestamp"]].append(row)
for timestamp, verdict in expected.items():
    found = [row["verdict"] for row in by_time.get(timestamp, [])]
    if found != [verdict]:
        fail(f"Expected one {verdict} decision at @{timestamp}, found {found}.")
extra = sorted(set(by_time) - set(expected), key=str)
unexpected = [t for t in extra if t not in response_times or len(by_time[t]) != 1]
if unexpected:
    fail(f"Unexpected replay rows at {unexpected}.")
if any(row.get("errors") for rows in by_time.values() for row in rows) or report.get("rejected"):
    fail("Replay reported evaluation errors or rejected events.")
note = f" ({len(extra)} response-event row(s) also reported)" if extra else ""
print(f"Six expected request decisions in the synthetic dispatch replay{note}.")
PY
