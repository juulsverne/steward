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
printf '%s\n' "$version" > "$run/version.txt"
if ! "$dogwood_bin" schema mcp --manifest "$bundle/tools.json" -o "$run/actions.cedarschema" 2> "$run/schema.stderr"; then
  cat "$run/schema.stderr" >&2
  exit 1
fi
"$dogwood_bin" validate "$bundle/candidate.dw" --policy-schema "$run/actions.cedarschema" --format json > "$run/validation.json"
"$dogwood_bin" replay "$bundle/candidate.dw" --policy-schema "$run/actions.cedarschema" --trace "$bundle/dispatch.trace" --format json > "$run/replay.json"
python - "$run/replay.json" <<'PY'
import json
import sys

with open(sys.argv[1], encoding="utf-8") as handle:
    report = json.load(handle)
rows = report["verdicts"]
expected = [(0, "deny"), (1, "allow"), (3, "deny"), (4, "allow"), (6, "allow"), (86407, "deny")]
if ([(row["timestamp"], row["verdict"]) for row in rows] != expected
        or any(row["errors"] for row in rows) or report.get("rejected")):
    raise SystemExit("Unexpected replay decisions or evaluation errors. Inspect the saved report.")
print("Six expected decisions in the synthetic dispatch replay.")
PY
