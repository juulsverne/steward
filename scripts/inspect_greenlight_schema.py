"""Read the public manifest with AWS's Greenlight 0.2.1 No Target and Gateway schema code.

Run with the official agent-policies skill directory on PYTHONPATH. This diagnostic
uses its local readers only. It never contacts a gateway or calls a solver.
"""
import hashlib
import json

from scripts.agentcore.schema_generator import action_schema
from scripts.no_target.schema import actions_of, manifest

from agent.greenlight import DEFAULT_MANIFEST, tool_manifest


def main():
    raw = DEFAULT_MANIFEST.read_bytes()
    current = tool_manifest()
    if json.loads(raw) != current:
        raise SystemExit("Manifest has drifted from Steward's registry")
    normalized = manifest(raw.decode("utf-8"))
    if normalized is None:
        raise SystemExit("The AWS No Target reader rejected the tool manifest")
    tools = json.loads(normalized)["result"]["tools"]
    if [t["name"] for t in tools] != [t["name"] for t in current["result"]["tools"]]:
        raise SystemExit("The AWS reader changed the set or order of tool names")
    # A deployed gateway prefixes actions with its target name. This target is synthetic.
    gateway_tools = [{**tool, "name": "Steward___" + tool["name"]} for tool in tools]
    projected = action_schema(gateway_tools)
    names = {tool["name"] for tool in gateway_tools}
    if names - set(actions_of(projected)):
        raise SystemExit("The local Gateway projection omitted a Steward tool")
    print(json.dumps({
        "evidence_type": "offline_aws_toolkit_schema_read",
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "no_target_tools": len(tools),
        "synthetic_gateway_target": "Steward",
        "projected_domain_actions": len(names),
        "projected_schema_sha256": hashlib.sha256(projected.encode()).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
