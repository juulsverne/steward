# Steward

**An AI agent that follows a neighborhood problem from report to verified cleanup.**

A service ticket says “completed.” A newer photo still shows a couch on the sidewalk. Who notices the mismatch, arranges the next step, and checks that the work actually happened?

I built Steward for that gap: an agent that investigates community reports, coordinates approved cleanup within a defined budget, and requires evidence of completion before allowing a simulated payment. The agent gets real responsibility, while authority, money, and verification stay under explicit software rules.

Built in response to the **AWS Agents for Humans Hackathon**, Good Neighbor Agents track. Steward is a working end-to-end prototype of one deliberately scoped scenario: a live Bedrock agent, a policy-enforcing API, persistent state, proof inspection, and five React surfaces, backed by automated tests and dated verification receipts.

[Explore the demo](#explore-the-demo) · [How it works](#how-it-works) · [Run locally](docs/RUNNING.md) · [Architecture](docs/ARCHITECTURE.md)

![Steward operations board showing one resolved cleanup, its map location, and the remaining simulated district budget](docs/evaluations/ui/15-board-1280-light.png)

*Prototype screenshot refreshed September 16, 2026 from a relocated replay of saved demo state. The Loop location and case are seeded; the $72 expense is simulated. This is not a new agent run. [Relocation notes](docs/evaluations/2026-09-16-loop-relocation.md).*

## The idea

Reporting a problem is only the beginning. Someone still has to connect duplicate observations, decide whether the issue persists, establish who can act, arrange work, and inspect the result. A closed record and a crew's completion claim can both disagree with the physical evidence.

Steward tests whether an agent can carry that context across the whole process, including knowing when to wait and when to bring a decision back to a person, without holding authority, money, or verification it should not have. It was also a hands-on way to go deep on Strands Agents, Amazon Bedrock, and the practical work of hosting an agent-backed application on AWS.

The prototype focuses on **one dumped couch in a seeded Chicago neighborhood**. The small scenario is deliberate: it puts every consequential decision on screen, from conflicting evidence and spending permission to failed proof, human intervention, and resolution.

## A walkthrough in one minute

| Reported condition | Incomplete cleanup | Accepted completion |
|---|---|---|
| ![Synthetic demo photo of the dumped couch](data/images/before.jpg) | ![Synthetic demo photo of partial cleanup with material left behind](data/images/middle.jpg) | ![Synthetic demo photo of the cleared sidewalk](data/images/after.jpg) |
| Investigate the report | Deny simulated payment | Verify and resolve |

*These are synthetic test images, not photographs of a real service job. [Image provenance and generation prompts](data/images/PROVENANCE.md).*

1. **Wait for enough evidence.** The first report scores 65 against a 70-point action threshold. A seeded 311 record says the work is complete, so Steward records the conflict and waits.
2. **Reconcile the contradiction.** A second independent report raises the evidence score to 85. Two observations newer than the official completion confirm the dispute; crediting the matching record brings the score to 100.
3. **Arrange authorized work.** Steward selects an eligible provider. The API checks the district's authority and budget, calculates the fixed $72 quote, and reserves the funds for a simulated dispatch.
4. **Reject incomplete work.** The first completion proof scores 90 against 95 required. The API blocks payment and sends the exception to the operator.
5. **Resume after human direction.** The operator requests completion. Fresh proof scores 100, permitting one simulated payment and resolving the case. The $500 demo budget ends at $428 available.

The scores come from explicit rules over stored evidence and structured image findings; they are not model confidence percentages.

## Explore the demo

**Without running anything:** the board above and the [full issue-detail screenshot](docs/evaluations/ui/14-issue-1280-light.png) show the saved outcome. The [UI walkthrough](docs/evaluations/2026-09-14-ui-walk.md) includes desktop, mobile, light, and dark screenshots, with the evidence behind each step.

**Hosted deployment:** the EC2 + CloudFront deployment, its costs, and its acceptance evidence are documented in the [hosting notes](docs/HOSTING_DECISION.md). That deployment predates the Loop relocation, so the screenshots and the local guide show the current demo.

**Run a fresh scenario:** follow the [local setup and demo guide](docs/RUNNING.md). Live agent runs require your own AWS Bedrock access and incur inference costs. Offline tests and the scoring harness require no AWS credentials.

The persona switcher is a sandbox role selector, not production authentication. District authority, providers, budget, addresses, community feed, and the 311 record are seeded. Image inputs are synthetic. Agent and vision inference in the recorded live runs used real Bedrock calls; dispatch and settlement are simulated. No real municipal work or money is authorized.

## How it works

**Python · FastAPI · SQLite · Strands Agents · Amazon Bedrock · React · TypeScript · Vite**

```mermaid
flowchart LR
    UI[Resident, operator, and crew screens] --> API[FastAPI: policy and mutations]
    Agent[One Strands agent on Bedrock] -->|HTTP tools| API
    API --> DB[(SQLite: cases, budget, journal)]
    API --> Vision[Bedrock image inspection]
```

The API schedules bounded agent invocations as events arrive. The agent interprets evidence and chooses tools; the service owns the records and decides whether each requested change is allowed. The image inspector returns structured findings, which deterministic code scores.

| Engineering decision | Why it matters | Where to look |
|---|---|---|
| Enforce policy at every mutation | A model's proposed action cannot bypass authority, budget, or completion requirements—even when the API is called directly | [Policy](src/agent/policy.py), [API](src/agent/api.py) |
| Keep state across invocations | Reports, decisions, pending work, and effects survive beyond one conversation | [Store](src/agent/store.py), [Runtime](src/agent/runtime.py) |
| Make spending transactional | Reservations and settlement are designed to prevent duplicate jobs or payments during retries and recovery | [Operations](src/agent/operations.py), [Recovery contract](docs/API.md#durable-processing-and-recovery-b12) |
| Separate interpretation from scoring | Vision findings feed inspectable rules; the model does not invent prices or award itself permission | [Vision](src/agent/vision.py), [Scoring](src/agent/scoring.py), [Verification](src/agent/verification.py) |
| Use the same HTTP boundary for agent and app | Policy stays in one service, with typed tools and actor-bound actions | [Agent tools](src/agent/tools), [Frontend](frontend/src) |

The deployment ran on **EC2 + CloudFront**, with retained EBS storage for SQLite and images and private S3 backups. The [architecture document](docs/ARCHITECTURE.md) and [hosting decision](docs/HOSTING_DECISION.md) explain the implemented topology and the alternatives considered.

## What shipped

The repository contains the agent workflow, policy-enforcing API, persistent storage, proof inspection, demo driver, and five React surfaces: Operations Board, Issue Detail, Operator Inbox, Crew Form, and Resident intake.

Each result below links to its dated receipt from September 13–14, 2026:

- **16/16 local API acceptance criteria** in a repeated live Bedrock workflow, with the UI inspected against the resulting state. [Acceptance and UI evidence](docs/evaluations/2026-09-14-ui-walk.md).
- **Hosted acceptance on EC2 + CloudFront:** criteria 1–15 passed, and state persisted through a service restart and an instance reboot. [Hosted evidence](docs/evaluations/2026-09-14-hosted-acceptance.md).
- **706 offline tests passed** on the clean-install candidate, none requiring AWS credentials. [Clean-install receipt](docs/evaluations/2026-09-14-clean-install.md).
- **68 frontend tests passed** for the reviewed UI release. [Release receipt](docs/evaluations/2026-09-14-ui-release.md).
- **12/12 expected outcomes** in the vision qualification check, a narrow fixture-based component check rather than a general accuracy benchmark. [Vision report](docs/evaluations/2026-09-13-vision-spike.md).
- **About $3.75 of Bedrock inference per full couch walk**, measured in CloudWatch across 60 model invocations; image tokens dominate. [Cost measurement](docs/evaluations/2026-09-14-hosted-acceptance.md#acceptance-driver-run).

The scope is deliberate: one seeded scenario, synthetic images, and simulated dispatch and payment. The point was to prove the control loop, not to move real money or authorize real municipal work, so the prototype does not establish production reliability, real-world image verification accuracy, or operational impact for a city or neighborhood.

## What this project taught me

The most useful part of the build was working out the boundary between an agent's judgment and the system's authority. Choosing to wait, refusing a payment, and resuming after a human decision needed as much care as the successful cleanup path. Persisted records and visible evidence made those choices possible to inspect after the agent finished running.

## Steward V2

The first Policy Lab experiment runs offline. It exports the 25 tools available to Steward and exercises the district’s spending, evidence and rework rules against the actual application. One test submits the same settlement request with two different stored findings and checks the resulting ledger in each case. The Greenlight No Target candidate and cloud verification status are recorded alongside the checks. [Run the experiment](governance/greenlight/README.md) · [December results](docs/evaluations/2026-12-01-policy-lab.md) · [Technology roadmap](docs/REINVENT.md)

## Next

- **Broader evaluation:** run the [22-scenario evaluation](docs/EVALUATION.md) across varied cases and images beyond the seeded couch.
- **Browser-driven acceptance:** a complete acceptance walk driven through the UI end to end.
- **Managed runtime:** move the same agent and tools onto Amazon Bedrock AgentCore.
- **Hosted hardening:** repeated hosted runs, plus instance-replacement and backup-restore drills.

The larger neighborhood-operations concept lives in [VISION.md](docs/VISION.md); it is future direction, not shipped functionality.

## Dig into the project

- [Run locally](docs/RUNNING.md): installation, AWS configuration, seeding, reset, troubleshooting, and offline checks.
- [Product requirements](docs/PRD.md): original goals, actors, scope, and policy rules.
- [Architecture](docs/ARCHITECTURE.md): services, storage, tools, and deployment boundaries.
- [Model selection](docs/MODEL_SELECTION.md): role-specific model evaluation and qualification gates.
- [Documentation index](docs/README.md): build plans, evaluation protocols, and dated receipts.

## License and provenance

[MIT](LICENSE). Built from a generic Strands/Bedrock starter, with project-specific agent, service, UI, and demo work added here. [Data and asset provenance](data/README.md) documents the seeded fixtures and synthetic inputs.
