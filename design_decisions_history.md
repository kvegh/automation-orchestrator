# Design decisions history

## Use ServiceNow for incident tickets — recorded 2026-12-09 22:36 CET

The user selected ServiceNow for the approved incident workflow's ticket steps.
Create an incident ticket and close it after successful repair/verification, as
already agreed for the workflow. This resolves the ticket-system question and
supersedes the earlier unselected-service notes. Other ticket products are not
selected. Exact message time was unavailable; the heading records note time.

This selects the system, not an implementation interface or live connection.
Instance configuration and credentials remain protected inputs. No ServiceNow
resource, credential, integration or ticket is created by this documentation.
The AI provider/model remains undecided: the user requested an explanation of
model access before selecting a service. Do not treat that clarification as a
provider choice or ask for secret values in chat.


## Let CloudNativePG select PostgreSQL — recorded 2026-12-09 22:34 CET

The user decided: "the PG version will be chosen by the operator."
Retain the existing Cluster definition without an explicit imageName. The
operator selects the PostgreSQL image; do not add a PostgreSQL 15 pin. This
resolves the database-version question and supersedes the earlier pending
explicit-image proposal. It preserves current behavior and avoids maintaining
a separate image selection in this installer. Operator approval/update policy
is a separate matter and is unchanged by this decision.

This is a user decision, not a new deployment result or a claim that the
previous runtime version was verified. The historical database version remains
unknown. No code, database migration or live configuration change is needed.
Exact message time was not available; the heading records documentation time.


## Require TLS verification (0.1.0) — 2026-12-09 22:29 CET

The original Q6 proposed removing the TLS opt-out entirely. The user answered
Yes at 2026-12-09 00:43:41 CET (2026-12-08 23:43:41 UTC). This supersedes the older
optional-TLS survey decision below; the earlier task note's December 8 CET date
was imprecise. The same source writer's supported native re-review accepted this
evidence before the change proceeded. No permission or alternate writer bypass
was used.

Deployment and the separate cleanup job now require TLS verification. The
private companion removes the survey choice. Legacy opt-out inputs cannot
change this policy, and Orchestrator's identity-provider/integration payloads
set insecure_skip_tls_verify to false. Trusted CA inputs remain; OpenShift OAuth
login still uses system trust, while the supplied cluster CA applies to Kubernetes
API requests. No new CA installation mechanism is added.

All 25 regression tests passed in 131.182 seconds in the existing offline
Core 2.20.10 execution image, with no host mounts, network, pulls or installations.
They cover mandatory verification, rejection of legacy opt-outs, trusted CAs,
execution/SSO identity separation, repeat credential reuse, cleanup and secret
masking. Both private surveys retain their password fields and omit the TLS
choice. This is source regression evidence, not live cluster acceptance.

The full WF7 rewrite, exact backend credential-host field, workflow implementation,
role grants and deployed acceptance remain incomplete. Operator approval behavior
is unchanged: Manual subscriptions with the selected InstallPlan approved by the
deployment job. No exact version pin or background Automatic approval is adopted.

Corrected a prior unsupported PostgreSQL inference in documentation: the existing
deployment succeeded, but its actual database version was not recorded. Source
uses the operator default. PostgreSQL 15 is the documented product requirement,
not a verified historical runtime version. Selecting an explicit database image
remains a pending proposal, not a repair for an observed failure.

Implementation commit: `4bd5a90` (public source 0.1.0). This remains a local
checkpoint pending the paired rewrite and backend-schema verification.

## Prepare separate execution credentials (0.0.1) — 2026-12-09 CET

Source preparation: `ce1f23a`; paired private account/credential preparation:
`412478a` (0.3.0). Both are local checkpoints pending the remaining rewrite and
backend-schema verification, not completed published WF7 delivery.

Implemented the approved separation in source: the attached native AAP
credential supplies the limited execution login; the existing administrator
inputs are used separately for SSO bootstrap. Protected preflight rejects absent
execution credentials or an attached credential for another AAP origin before
OpenShift changes. The Orchestrator credential is created/reused as AAP Workflow
Execution, and credential writes stay masked during verbose debugging.

This adds the public repository's first tracked numeric VERSION; neither local
nor remote release tags were found. Private companion preparation is 0.3.0.
No operator, PostgreSQL, TLS-policy or automatic-cleanup change is included.

All 23 focused and existing regression tests passed in 93.461 seconds under
actual core 2.20.10, existing EE digest
`sha256:e6451a10cf50ed78db85282ecbd89bce6639dafeadb185124d7b743d9f7c495b`.
The offline container used no host mounts, external network or installation.
An earlier host-core 2.16 run passed the 15 account/target checks, but is not
target-runtime acceptance. The test module's explanatory docstring was updated
after the target run; no executable test behavior changed.

These are source-wiring tests, not live Orchestrator acceptance. Official 2026.8
documentation requires an AAP Host field in the credential. The old payload
omits it and the exact wire identifier was not established from available
official examples. Inspect the deployed credential-type detail schema before
completing that field and accepting a real credential POST. No speculative field
name, live account, role grant or new Orchestrator deployment is claimed.

## Retain the separate SSO cleanup job — 2026-12-09 21:03 CET

The user explicitly decided to keep the separate cleanup job. Retain the
explicit operation that removes the selected Orchestrator SSO application
between disposable clusters. Do not remove that application automatically in
the deployment job. This avoids extra deployment logic and keeps application
removal an explicit action. The existing separate playbook and job remain the
baseline; the alternative automatic-cleanup proposal is withdrawn.

## Approve a limited AAP execution account — 2026-12-09 20:52 CET

The user approved a dedicated service account with Execute access only to the
job templates needed by the three WF7 demonstrations. The selected account
name belongs in the private configuration. Organization Execute and administrator
rights were not approved for this account. Required SSO bootstrap administration
remains separate from workflow execution. The permission grants and account
still need implementation and live verification; this records the decision.
It supersedes the pending service-account proposal in the earlier checkpoint.

## WF7 scope and review checkpoint — 2026-12-09 19:46 CET

Reconciled the existing WF7 task record (`bead-wd-0gnz.45.29`) with the unchanged
installer. That record attributes these decisions to the user on 8 December
2026 (exact message times unavailable): use a disposable externally supplied
OpenShift cluster; retain AAP SSO; register a separate Orchestrator deployment
job with protected cluster-URL/admin-password launch inputs; verify TLS against
the public AAP origin; create three demonstration workflows (CVE response,
incident remediation and self-service VM deployment), with approvals and calls
to existing AAP automation. These are recorded scope decisions, not implemented
or live-verified rewrite behavior. They supersede the earlier visualization-only
backlog boundary for WF7. The existing installer and surveys remain the old code.

Official Automation Orchestrator 2026.8 documentation now establishes a supported
[workflow creation API](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/develop-manage_workflows_through_the_api),
including `POST /api/v1/workflows`; the earlier unknown-endpoint assumption is
superseded. [Integration credentials](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/configure-integrations_in_the_automation_orchestrator)
serve discovery/health checks, while workflow runtime credentials are configured
separately. SSO does not by itself prove per-user AAP job authorization. Exact
builder dropdown filtering remains a live-verification gap.

The official [system requirements](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/install-automation_orchestrator_system_requirements)
specify PostgreSQL 15. Selecting an explicit database image remains a proposal
pending the user's approval; no database choice or migration is adopted here.

Still pending: the proposed limited AAP service account, stale OAuth-application
lifecycle, operator update/version policy and database-version choice. The old
Organization Execute suggestion was not approved; a narrower demo-template
permission proposal is awaiting the user's answer. No rewrite, cluster change,
dependency installation or new deployment occurred in this review.

This retrospective uses the repository's Git history and its documentation. Historical
rationale below is documented in those sources; no deployment details or secret values are
recorded here.

## Keep workflow visualization in the future Git backlog

Implementation: `7b7ac5a`.

The owner moved live workflow visualization out of active work and into the
repository's future TODO. The backlog retains the native workflow canvas scope:
steps, execution status and results. The first workflow will be selected when
the work is scheduled, so that choice no longer blocks current acceptance.
README links the backlog. This documentation change does not implement a live
view or change the deployed environment.

## Select the intended AAP explicitly for integration and cleanup

Implementation: `e3d32ba`.

The encrypted repository vault selected the original AAP automatically. Restoring those job
templates elsewhere could therefore configure or clean up the original instance. Deployment and
cleanup now accept the intended HTTPS origin and its admin credentials at launch and never read
that vault implicitly. Deployment validates supplied inputs before OpenShift changes; omitting
all AAP inputs still permits standalone deployment. An existing identity provider or integration
pointing elsewhere causes a failure instead of silently retaining the old target.

Cleanup requires exact application names, rejects ambiguous or unexpected lookup results before
deleting applications, and uses only paths built from the explicit target. It follows the AAP 2.7
Gateway authentication flow documented in the local security guide: Basic authentication creates
a temporary Gateway token, Bearer authentication performs cleanup, and an always task revokes the
token after success or failure. Orchestrator application setup keeps its supported admin
username/password API contract. AAP TLS validation defaults to enabled; no platform authentication
settings are changed.

Both full playbooks passed syntax checks in the already cached supported execution environment,
run read-only with networking disabled. Eleven local behavior tests passed using actual Ansible
tasks and a local HTTPS Gateway double with a trusted test certificate. Coverage includes missing
and unsafe inputs, empty standalone survey inputs, target drift, exact name selection, ambiguous
results, missing applications, deletion failures, token revocation, and protected secrets. No live
Orchestrator deployment or AAP application cleanup was run.

## Preserve explicit Yes/No meaning across native survey value types

Implementation: `3f0fc603e0812b5a1d5d8dae07789dab181dc5ef`.

The first native deployment stopped at the initial type guard before any cluster
changes: the AAP job record held Yes, but its runtime value failed the string
test. The guard now accepts only the exact Yes/No strings or genuine boolean
equivalents, with false retaining certificate verification. Numbers, arbitrary
truthy strings and container values remain rejected. Invalid answers report only
their type, and a credential-free message records the selected verification mode.
The template and CaC default remain No.

Eight focused actual Core 2.20 security tests passed, covering both Yes forms,
native false, legacy-flag rejection, malformed values, protected results and CA
cleanup. This is input-handling proof, not completed cluster deployment proof.

## Resolve OpenShift collections through native AAP project requirements

Implementation: `9b64ee1`.

The shared Core 2.20 image supplies the approved Python clients but does not
bundle the OpenShift/Kubernetes Ansible collection group. The project's earlier
stock-image assumption therefore no longer matched the receiving execution
environment. Normal project requirements now request redhat.openshift 6.0.0 and
kubernetes.core 6.6.0 from the receiving organization's existing certified Hub
credentials. Both exact versions and their compatible dependency/Core ranges
were read from that Hub before this change.

The retained builder input has matching pins. No new image, credential, wrapper
or local package installation is introduced. Normal project synchronization and
the actual deployment still need to establish runtime acceptance; Hub metadata
alone is not a successful deployment.

## Require a launch-specific choice before skipping certificate verification

Implementation: `7ae8fb4`.

The owner explicitly chose a required deployment survey named Disable TLS
verification, default No. Only an exact Yes answer for that launch skips certificate
verification for deployment endpoints; HTTPS encryption and protected logging stay
enabled. No or omission verifies certificates. Malformed answers fail before
connections, and older verification variables cannot bypass No. Cleanup retains
its independent verified default. The CaC survey and saved variables must never
persist an opt-out default for later runs.

Eighteen actual Core 2.20 tests passed, including a self-signed HTTPS endpoint that
works only after Yes, default/missing/No rejection, malformed answer rejection and
continued masking of synthetic credentials. This changes the explicitly chosen
deployment policy; it does not establish a completed OpenShift deployment.

## Protect deployment results and verify certificate chains

Implementation: `d108d584826b9dfc13be001ae3bb58ec5b34deef`.

Preparation for a new explicitly requested deployment exposed a generated administrator
password in the summary and unprotected registered token facts. The deployment block now
inherits secure logging, and the summary points to the existing Kubernetes Secret without
printing its value. The job template, credential sources and deployment architecture stay
the same.

OpenShift and Orchestrator certificate verification now default to enabled, matching AAP.
A trusted cluster CA can be supplied through protected launch variables and passed to the
native Kubernetes modules using a temporary file, removed on success or failure. This
supports privately signed API certificates without accepting an unverified certificate or
disabling TLS checks.

Fifteen actual Ansible tests passed under Core 2.20 with synthetic credentials and local
HTTPS services. They include rejection of an untrusted server before sending credentials,
masking token facts and authenticated responses, a password-free summary, and CA-file
cleanup after failure. The existing HTTPS test server was corrected to consume and check
POST bodies before replying; early replies caused broken pipes with Core 2.20. These are
offline results, not proof of deployment to a cluster. The generic cached test image lacks
the Kubernetes collection group needed for a full playbook syntax check; that check did
not establish success in that image. No new dependencies were installed for verification.

## Deploy through Ansible and reuse the supported execution environment

Implementation: `d949bf0`.

The initial standalone repository contains the OpenShift deployment, optional AAP integration,
and AAP cleanup playbooks. The documented choices were to use certified OpenShift modules
instead of an `oc` command workflow, install the operators through OLM, and use the supported
execution environment with its existing collections. CloudNativePG provides a disposable demo
database; the documentation explicitly distinguishes this from a supported production database.
Orchestrator's `setup_aap_oidc` API handles AAP application registration, preserving that API's
supported username/password contract.

## Keep the collection list outside the project-sync requirements path

Implementation: `eac17c5`; comment correction: `8a686d7`.

The collection requirements moved under `execution-environment/` because the configured Galaxy
source could not supply them during project sync. The existing supported image already contained
the required collections, so installing them again at sync time was unnecessary. The builder
configuration retains the list for a possible future custom image. The following commit corrected
the explanation of how the builder resolves its relative path; it changed no behavior.

## Record validation after splitting out the repository

Documentation: `5d41b68`.

The repository records a successful end-to-end run after the split, including Vault loading,
operators, database, Orchestrator, and AAP integration. This is historical validation of the old
implicit-target implementation. It does not validate later explicit-target changes or a new
environment.
