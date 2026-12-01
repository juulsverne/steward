# Steward development instructions

Steward is a public engineering project for autonomous neighborhood operations. Build capabilities that help a district investigate a physical condition, establish responsibility, arrange permitted work, verify the result and account for delegated spending. V2 expands the September prototype. The competition deadline and tier ordering are historical.

- Read README.md, docs/PRD.md, docs/ARCHITECTURE.md, docs/DEMO.md and docs/REINVENT.md before changing the workflow. docs/BUILD_PLAN.md and docs/evaluations/ preserve the original build decisions and dated receipts. Keep the seeded couch run reproducible with docs/RUNNING.md, the locked dependencies and the sixteen acceptance criteria.
- One Strands agent and the qualified Bedrock configuration remain the baseline. Follow docs/MODEL_SELECTION.md and docs/EVALUATION.md for changes to models or harnesses. Run candidates against the same fixtures, include failures and account for total cost per correct outcome.
- Use the typed domain operations and existing durable HTTP lifecycle. FastAPI and the persistent transaction own authority, quotes, budget, operator decisions, proof acceptance and simulated settlement. Keep leases, fencing, revisions, idempotency and acknowledgments intact across restarts. The model may propose an action and provide evidence references.
- Give the domain agent only its named tools. Keep service credentials, internal control operations, shell and filesystem access outside its tool surface. Governed execution must stop on missing authorization. Keep offline tests usable without AWS credentials.
- Record the tool version, target, assumptions and result of each policy check. Keep formal results, finite replays and application tests separately identifiable. Preserve counterexamples and inconclusive results. Keep credentials, private traces and Greenlight workspaces out of Git.
- Use isolated demo data and simulated dispatch and settlement. Label live inference, recorded replays, synthetic evidence, seeded data and simulated effects where people see them. Publish structured findings and observable decisions. Keep hidden reasoning private.
- Build Policy Lab from the evidence in the case. Follow .impeccable.md for civic design and accessibility. Keep operator, crew and resident permissions at the service boundary.
- Establish a baseline before implementation. Use focused adversarial and successful-workflow tests and an independent review for authority-sensitive changes. Get Cara's approval for installations, credential or IAM changes, paid provisioning, pushes, publication, merging and deployment.
- When Cara requests Claude or Fable delegation, use `/Users/cara/.local/bin/claude -p`. Pass the requested `--model` and `--effort` explicitly when provided. If the CLI is unavailable or fails to start, report the failure. Use a different delegation mechanism only if Cara requests it.

## Working on Policy Lab

Change a model-visible tool in the [typed operation registry](src/agent/tools/protocol.py). Regenerate the [MCP manifest](governance/greenlight/tools.json) with `uv run --no-sync python -m agent.greenlight`. Review the Dogwood allowlist separately when the tool surface changes. A new registry entry requires an explicit decision about what the agent may do.

Run these checks from the repository root in the existing locked development environment. Both run offline.

```bash
uv run --no-sync python -m agent.greenlight --check
uv run --no-sync pytest -q tests/test_greenlight_schema.py tests/test_policy_lab.py
```

The December 1 receipt records that the AWS toolkit read all 25 tool definitions locally. Dogwood type-checking, trace replay and AWS service verification were pending at that checkpoint. Before reporting a new result, match its tool version, schema and effective policy set to the candidate under review. Use the runbook to reproduce the check and retain a new dated receipt. [Greenlight runbook](governance/greenlight/README.md) · [December 1 evidence](docs/evaluations/2026-12-01-policy-lab.md)
