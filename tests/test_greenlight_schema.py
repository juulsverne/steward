"""The analysis surface follows the domain tools exposed to Strands."""

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from agent.greenlight import DEFAULT_MANIFEST, main, tool_manifest
from agent.tools.durable import CONTROL_OPERATIONS
from agent.tools.protocol import OPERATIONS, ROUTES, build_command
from agent.tools.steward import StewardAgentTool


@pytest.fixture(scope="module")
def schemas():
    manifest = tool_manifest()
    return {tool["name"]: tool["inputSchema"] for tool in manifest["result"]["tools"]}


def test_checked_in_manifest_matches_registry_and_skips_host_controls():
    path = Path(__file__).resolve().parents[1] / DEFAULT_MANIFEST
    assert main(["--check", "--out", str(path)]) == 0
    manifest = json.loads(path.read_text(encoding="utf-8"))
    assert manifest["jsonrpc"] == "2.0" and manifest["id"] == 1
    tools = manifest["result"]["tools"]
    names = [tool["name"] for tool in tools]
    assert names == sorted(OPERATIONS)
    private = (ROUTES.keys() - OPERATIONS.keys()) | CONTROL_OPERATIONS
    assert private.isdisjoint(names)
    assert {"submit_proof", "accept_job", "check_in", "current_time"}.isdisjoint(names)
    for tool in tools:
        spec = StewardAgentTool(tool["name"], None).tool_spec
        assert tool == {
            "name": spec["name"],
            "description": spec["description"],
            "inputSchema": spec["inputSchema"]["json"],
        }
        Draft202012Validator.check_schema(tool["inputSchema"])


def test_manifest_check_detects_stale_or_missing_files_without_writing(tmp_path):
    path = tmp_path / "tools.json"
    check = ["--check", "--out", str(path)]
    assert main(check) == 1
    assert not path.exists()
    assert main(["--out", str(path)]) == 0
    assert main(check) == 0
    path.write_text("{}")
    assert main(check) == 1
    assert path.read_text() == "{}"


def test_default_manifest_check_is_independent_of_working_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main(["--check"]) == 0
    assert not any(tmp_path.iterdir())


@pytest.mark.parametrize(("tool", "valid", "forged"), [
    ("dispatch_vendor", {"plan_id": "p1", "vendor_id": "v1", "expected_issue_revision": 1},
     {"price_cents": 1, "budget_cents": 100000}),
    ("release_payment", {"job_id": "j1", "submission_id": "s1", "expected_job_revision": 2},
     {"verification_score": 100}),
    ("request_rework", {"decision_id": "d1", "expected_job_revision": 2},
     {"actor_id": "operator", "approved": True}),
])
def test_spending_tools_accept_saved_references_and_reject_forged_authority(
    schemas, tool, valid, forged,
):
    validator = Draft202012Validator(schemas[tool])
    validator.validate(valid)
    assert build_command(tool, valid).mutation
    for key, value in forged.items():
        proposal = {**valid, key: value}
        assert not validator.is_valid(proposal)
        with pytest.raises(ValueError):
            build_command(tool, proposal)


@pytest.mark.parametrize(("basis", "route"), [
    ({"kind": "authority", "issue_id": "i1", "expected_issue_revision": 2,
      "reason_code": "retained_hazard"}, "escalate_issue_exception"),
    ({"kind": "completion", "job_id": "j1", "expected_job_revision": 2, "submission_id": "s1",
      "verification_id": "v1", "denial_event_id": 1, "reason_code": "area_clear"},
     "escalate_completion_exception"),
])
def test_analysis_schema_preserves_each_escalation_variant(schemas, basis, route):
    tool = "escalate_to_operator"
    validator = Draft202012Validator(schemas[tool])
    validator.validate({"basis": basis})
    assert build_command(tool, {"basis": basis}).operation == route
    forged = {"basis": {**basis, "operator_approved": True}}
    assert not validator.is_valid(forged)
    with pytest.raises(ValueError):
        build_command(tool, forged)
