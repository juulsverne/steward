"""Export Steward's model-visible tool contracts for Greenlight No Target analysis."""

import argparse
import json
import sys
from pathlib import Path

from .tools.protocol import OPERATIONS

# Anchor to the repository root (src/agent/greenlight.py -> repo) so checks work from any cwd.
DEFAULT_MANIFEST = Path(__file__).resolve().parents[2] / "governance" / "greenlight" / "tools.json"


def tool_manifest() -> dict:
    """Return a static MCP tools/list response from the domain agent's registry."""
    tools = [
        {"name": op.name, "description": op.description, "inputSchema": op.input_schema()}
        for op in sorted(OPERATIONS.values(), key=lambda op: op.name)
    ]
    return {"jsonrpc": "2.0", "id": 1, "result": {"tools": tools}}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--check", action="store_true", help="detect a missing or stale export")
    args = parser.parse_args(argv)
    content = json.dumps(tool_manifest(), indent=2, sort_keys=True) + "\n"
    if args.check:
        if not args.out.is_file() or args.out.read_text(encoding="utf-8") != content:
            print(f"Missing or stale tool manifest: {args.out}", file=sys.stderr)
            return 1
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_bytes(content.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
