# TODO

Deferred summaries; resume only with user direction. Scores are agent estimates.

## Deferred WF7 workflows

**Three demo workflows** (`bead-wd-0gnz.45.29.1`, **7/10**) using existing automation:

- **CVE response:** affected-host check → AI risk summary → approval → patch
  Test → verify → approval → patch Prod → report, using Sniper patching.
- **Incident remediation:** alert/EDA → AI analysis → ServiceNow ticket →
  approval → AIOps remediation → verification → ticket closure.
- **Self-service VM:** request → policy check → approval → AutoDeploy's generic
  RHEL VM deployment → registration → notification.

- **AI selection** (`bead-wd-jqsa`, **6/10**): agree provider, model and hosting
  when workflows resume. ServiceNow is selected; its connection remains future
  work. Neither choice blocks the installer.
- **Execution and acceptance:** verify current template contracts, template-only
  Execute grants, filtering identity and separate discovery/runtime credentials.
  Complete deployed workflow tests for approval gates, downstream results and
  ticket closure, preserving unrelated resources and other projects' holds.

Installer acceptance does not prove these workflows. See the
[README](README.md) and [decisions](design_decisions_history.md) for existing
constraints and verification gaps.

## Historical visualization idea

Build a live workflow view inside Orchestrator's native canvas showing steps,
execution status and results. The later three-workflow selection supersedes the
older unspecified-first-workflow scope. Its explicit deferral remains in force.
