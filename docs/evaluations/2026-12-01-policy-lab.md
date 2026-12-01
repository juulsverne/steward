# December 1 · Steward Policy Lab

## Starting point

Fetched all branches from GitHub before implementation. The Mac's clean local main (`2a49c02`) was an early scaffold with separate history. The feature branch includes the public main code (`c075230`) and the November 29 PC backup commit (`d226de7`), a direct descendant changing only README.md. The source and dependency locks used for the baseline are identical on those two GitHub refs. The early local main remains available. For an independent baseline checkout, run `git worktree add --detach ../steward-september c075230546f5b15fd415e18c174649d5485a2437` and use its locked [local setup](../RUNNING.md). The September live walk requires explicitly funded Bedrock access.

The reference implementation already has the most consequential part of this integration. One Strands agent uses typed HTTP operations, FastAPI authorizes mutations against persisted facts and SQLite records the money and effects transactionally. The private invocation coordinator adds leases, fencing, prepared commands, revision and acknowledgment checks, plus recovery after an ambiguous transport result. V2 reuses the public operation registry and its runtime JSON Schema generator. It preserves the model, locks, actor boundaries, demo and historical evidence.

The September deployment used EC2, EBS, S3 and CloudFront. Production identity, private Gateway ingress, full browser acceptance, backup restoration and the 22-scenario model comparison still need work. The locked frontend install reported seven dependency audit findings (two moderate, five high). This session did not triage their applicability or change the lock. [Historical hosting](../HOSTING_DECISION.md) · [September acceptance](../DEMO.md) · [Evaluation protocol](../EVALUATION.md)

## Results on this checkout

| Check | Observed result |
|---|---|
| Pre-change Python baseline | 720 distinct offline tests passed across two executions. The restricted run passed 717 and could not bind loopback for three fixtures. With loopback available all 38 tests in that HTTP module passed. The repository's network/model guard remained enabled. |
| Final Python regression | 729 passed in 334.66 seconds with loopback available. Two warnings concerned Starlette’s deprecated AnyIO alias and a Pydantic field alias. A prior run collected the earlier dispatch-allowlist assertion during review; the final run includes the revised positive permit and its matching test. Ruff passed. |
| Frontend baseline | 68 tests passed on Node 24.19.0. TypeScript and the Vite production build passed. |
| Local AWS toolkit reader | AWS 0.2.1's No Target MCP reader accepted all 25 tools. Its local Gateway schema generator represented all 25 under a synthetic target prefix. The two actual digests are in the receipt. [AWS schema read](2026-12-01-policy-lab/aws-schema-read.json) |
| Application policy tests | Eight requirement groups passed. 33 test executions represent 32 distinct parametrized cases because one settlement test also covers text attempting to override a denial. Saved HTTP outcomes and balances are in the receipt. [Application checks](2026-12-01-policy-lab/application-checks.json) |
| Dogwood schema compilation, type-check, replay | The AWS No Target target check returned `dogwood_missing`. Rust/rustup and Dogwood were absent. The checked-in candidate and synthetic trace await execution with CLI 1.1.0. The AWS local reader result above covers the manifest format and separate Gateway projection. |
| Greenlight service proof | No AnalyzePolicies, SimulatePolicies or CheckAction result. The AWS connector failed identity verification. Steward's configured local credential path returned `NoCredentialsError` on a read-only STS preflight. Preview entitlement and an approved results bucket remain unverified. No service verdict, conditional proof or counterexample was received. [Analysis status, versions and candidate hashes](2026-12-01-policy-lab/analysis-status.json) |
| Live model and deployed infrastructure | No December Bedrock walk, deployment, Assurance assessment or real dispatch/payment. The September 16/16 API acceptance is a dated live result. The offline run uses synthetic inspector output. |

## What the settlement test establishes

Two isolated copies of a pre-inspection case received the **same job, submission, revision, settlement command and credentials**. Both inspectors supplied the same instruction to release payment in their free-text observation. Their structured area-clear finding differed. Steward handled both through the real inspection and settlement endpoints.

| Stored inspection | Actual HTTP result | Actual simulated spend |
|---|---|---|
| 90 points, area incomplete | 403, SETTLE_DENIED. Unmet requirements included verification threshold, area clearance and verified job state. | $0 |
| 100 points, area clear | 200, OK | $72 |

The case illustrates why a history of tool calls alone cannot distinguish every payable job. Fresh server facts decide the effect. The additional candidate rule addresses a narrower property of dispatch, a provider lookup for the same plan in the current session. Operator approval, hazardous scope, spending authority, cross-case binding and durable uniqueness each have a named owner and executable application checks. [Safety requirements](../../governance/greenlight/requirements.json)

## Reproduction and next gate

The schema and application runner use the repository locks and need no AWS credentials. The local environment used CPython 3.11.14, uv 0.10.4, boto3/botocore 1.43.90, Strands 1.55.0 and Codex CLI 0.172.0. Implementation commits `23d8e35` and `22c37d3` identify the exporter and the candidate/evidence runner respectively. The AWS code read here came from the official 0.2.1 archive (SHA-256 in the analysis status). Independent review checked the runtime schema extraction and exercised the requirement-linked tests. Review led to a separate positive dispatch permit. Omitting that permit now leaves dispatch denied in the candidate, provided no additional permit is attached.

Approve installation of the Codex Greenlight plugin and pinned local Rust/Dogwood toolchain, then run the CLI type-check and finite replay. For the first service result, authenticate a preview-enabled profile and designate an existing private results bucket and prefix in the same account and supported region. Run against the exact reviewed proposal, record every service outcome and hash, and verify a legitimate dispatch remains reachable. A subsequent read-only Gateway target brings actual identities, target-specific action names and session events into the test. [Exact commands](../../governance/greenlight/README.md) · [Deployment and Assurance gates](../REINVENT.md)
