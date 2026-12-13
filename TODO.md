# TODO

Source record IDs identify the deferred-work migration; continuation does not
require the original Beads database. Necessity scores are agent estimates from
the 2026-12-13 review, not new priorities or execution approvals.

## Deferred WF7 workflows

The owner selected all three workflows on 2026-12-08, then explicitly deferred
workflow deployment on 2026-12-09. This preserves the agreed behavior for future
continuation; it does not schedule work, grant live authority or claim delivery.
Resume only on the user's direction and establish current live ownership then.
Installer/core functional/repeat acceptance is complete for the selected test
installation; these workflows are separate.

- **Three demo workflows** — source `bead-wd-0gnz.45.29.1`, necessity **7/10**.
  The selected sequences, remaining dependencies and acceptance checks are below.
- **AI service/model selection on resumption** — source `bead-wd-jqsa`, necessity
  **6/10**. This remains a deferred design choice, with no current input request
  or installer blocker.

| Workflow | Approved sequence | Existing automation needed |
|---|---|---|
| CVE response | CVE input → affected-host check → AI impact/risk summary → human approval → patch Test → verify → human approval → patch Prod → report | Sniper patching check/patch automation and authorized Test/Prod targets |
| Incident remediation | Alert/webhook/EDA → AI analysis → incident ticket → human approval → AAP remediation → verify → close ticket | AIOps alert/remediation automation; ServiceNow is the selected ticket system |
| Self-service VM | Request → policy check → human approval → generic VM deployment → registration → notification | AutoDeploy's existing generic RHEL VM deployment capability |

Before resumption, identify the exact template names and survey/output contracts
on the receiving AAP. Grant the limited execution account Execute only on those
templates; no Organization Execute or administrator rights. Do not expand any
other project's target scope or resume its held campaign to satisfy a dependency.
The workflow builder's filtering identity and runtime credential precedence still
need verification. SSO and a healthy integration do not establish this behavior.

AI service/model and hosting remain unselected. Explain the compatible endpoint
options before requesting that decision when work resumes. Select protected
endpoint/model/credential references through the established owning repositories;
do not infer a provider from existing CLI profiles or request API keys in chat.
Keep discovery/health integration credentials separate from workflow runtime
credentials. ServiceNow selection is resolved; its connection,
credential and ticket lifecycle are not implemented/tested by the installer.

Implement small version-controlled deployed tests alongside each future workflow:
assert approvals gate the authorized actions, verify downstream results and ticket
closure where applicable, preserve unrelated resources, and produce machine-readable
pass/fail. Current tests cover installer/API basics only. Actual workflow JSON/API
payloads, grants and these tests remain undelivered; conceptual sequences are not
an executable workflow definition.

See [continuation guidance](documentation.md#continuation-and-recreation) and
[decision history](design_decisions_history.md) for accepted decisions, provenance
and compatibility gaps. Do not ask again for already resolved installer choices.

## Historical visualization idea

Build a live workflow view inside Orchestrator's native canvas showing steps,
execution status and results. The later three-workflow selection supersedes the
older unspecified-first-workflow scope. Its explicit deferral remains in force.
