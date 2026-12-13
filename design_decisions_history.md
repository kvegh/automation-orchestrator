# Design decisions history

## Keep transferred TODOs concise — 2026-12-13 14:42 CET

The user requested high-level summaries instead of detailed tracker transfers.
Shorten the added backlog entries to goals, essential constraints and finish
checks. Existing deferrals, access boundaries and acceptance gaps remain.
Documentation only; source version and deployed behavior are unchanged.

Implementation `5fec3e206d2ebb59984dcfe90bcd66abc4702697` matched fresh SSH
remote main; publication receipt recorded 2026-12-13 14:42:53 CET.

## Publish deferred-work documentation — 2026-12-13 14:32:23 CET

Documentation commit `00fe148400927c59bc6c048a9c7ef13cb486fb35` clarifies the
existing TODO, README and decision history for the two deferred workflow records.
An ordinary SSH push was followed by an independent fresh remote lookup: `main`
matched that exact commit at the timestamp above. Source remains 0.3.1; workflow
deployment, AI selection and live acceptance remain deferred or unverified as
documented. No runtime action or permission change accompanied this publication.

## Preserve deferred work in repository TODOs — 2026-12-13 CET

The user requested review of unfinished Beads records, transfer of deferred work
into each owning project's TODOs, and closure only after that transfer. The exact
user decision time is unavailable. Clarify the existing workflow backlog rather
than duplicate it: `bead-wd-0gnz.45.29.1` covers the three selected demo workflows
(agent necessity estimate 7/10); `bead-wd-jqsa` covers AI service/model selection
when they resume (6/10). The latter is deferred work, not an active input request.

Retain the explicit deferral, workflow sequences, least-privilege template grants,
credential separation and deployed acceptance requirements. The repository must
supply this information without the old tracker. This documentation transfer
changes no source version, workflow, runtime or permission and claims no new
deployment or acceptance result.

## Correct the label rollout scope — 2026-12-13 11:02:31 CET

The authorized label-only rollout selects the selected base-configured test AAP only. Earlier new-label
wording that included the main AAP was an agent inference, not user
authorization. This entry corrects that wording while preserving its
historical record. Production/main AAP is excluded from all label mutations.
No missing use cases, workload runs or schedule activation are selected.
Only this scope documentation changes: source versions, functional code,
CaC definitions and application pins remain unchanged. Actual test-target
readback belongs in the owning private rollout evidence.


## Project label alignment — 2026-12-13 10:39:53 CET

The user selected `orchestrator`, replacing `orchestrator-autodeploy` for Automation Orchestrator, as part of the
project-label correction. Keep the existing repository ownership: public setup
or code/documentation here, with receiving-AAP configuration in the existing
private companion where that project uses one. The user explicitly requested
CaC and each project's own documentation before label-only rollout to the main
AAP and the selected base-configured AAP. This grants no workload launch or
installation of absent use cases; existing deferrals and runtime choices remain.

Implementation changes the selected label definitions/associations and current
patch metadata. No secret value, image, account, permission or application
behavior is changed. Verification is limited to the source checks recorded by
the coordinating worker until actual receiving-AAP relationship readback. The
label CaC implementation is `d972152468dee95238d47991ca763fd7029b440d`; live application remains unverified.


Source-check note recorded 2026-12-13 10:42:35 CET.

Source verification: the paired private content parses with `orchestrator` on
both job templates and its owned inventory. Non-label object fields are identical
to HEAD. Strict offline production lint reports the same nine existing
indentation-style findings on untouched and updated private data; the new
inventory-label sequence adds none. Existing generated-data formatting is
retained to avoid unrelated churn, and lint is not reported green. No installer,
cleanup, live label apply or formal review ran in these checks.


## Complete installer and core functional acceptance — recorded 2026-12-11 00:51:43 CET

The approved initial installation of public 0.3.0 with private CaC 0.7.0 passed
on the selected disposable cluster and test AAP on 2026-12-11 (CET). It ran from
00:24:03 to 00:28:19 CET, taking 256.341 seconds, with 54 OK, 9 changed and no
failures. Operators, PostgreSQL, Orchestrator readiness and integration creation
passed. The unchanged deployed verifier subsequently passed actual administrator
login, authenticated identity and managed credential-type reads. Independent
application reads confirmed integration credential references and AAP origins.

The user separately approved one repeat using the same source, inputs and target.
It ran from 00:45:09 to 00:45:45 CET, taking 36.182 seconds, with 47 OK, zero
changed and no failures. All 186 job events were inspected; none reported a
changed or failed task. Independent checks from 00:47:33 to 00:47:43 CET confirmed
ready application/database resources, all four recorded resource identities,
all three Secret identities and values, the project identity and exactly one
unchanged integration, execution credential and identity provider. The unchanged
functional verifier passed again. Protected comparisons exposed no Secret values
or hashes; the private baseline was removed after comparison.

This completes the installer/core functional/repeat acceptance scope. Browser
SSO, actual AAP business-workflow execution, three demo workflows and exact
template grants remain unverified/deferred. AI selection and formal project
review remain separate. The application masks the execution username; credential
reference checks do not prove business-job execution. A nonfatal runtime
collection-version-metadata warning was observed in both runs; no TLS or
deprecation failure was observed. No cleanup or additional installer run followed.

This documentation-only update preserves versions and executable/input content.
Executable implementation: `478db5076debda0d0b39d9969f90f3f0f28bf2f8`;
verified deployed source: `1bf0b6a0c266ebaf916ad7db6683cf8b0476c84a`.

## Restore the owner-selected demo TLS baseline (0.3.0) — recorded 2026-12-11 00:15:00 CET

The user explicitly decided to skip SSL CA verification again because certificate
bootstrap adds too much overhead to this demo. This supersedes the earlier
mandatory-TLS decision for WF7. Reuse the supported native module parameters
with one project setting, `orchestrator_validate_certs: false`; no new survey,
confirmation, credential source or helper is introduced. HTTPS transport,
explicit target validation, separate SSO/execution credentials, protected output,
exact cleanup and temporary-token revocation remain.

Apply the setting consistently to OpenShift authentication/resources, Orchestrator
API requests, AAP integration flags, cleanup and the deployed functional verifier.
An explicit true override remains available with the existing optional CA inputs.
The default false path skips API CA staging. This accepted demo exception trades
server identity verification for simpler disposable-cluster setup; it grants no
global TLS/SSH change or additional live target access. Existing certified
OpenShift modules and Ansible URI implementation remain unchanged in ownership.

All 30 source regressions passed in 82.568 seconds under the existing offline
Core 2.20.10/Python 3.12.15 image, with no external networking, host mounts,
installation or real credentials. They exercise complete self-signed cleanup,
actual deployed-verifier tasks, explicit true rejection and trusted CA success,
CA staging/cleanup, HTTPS preflight and secret suppression. Cleanup and functional
verifier syntax checks passed in that same runtime. YAML/Python parsing and
whitespace checks passed. The local image has no installed collection paths, so
full installer collection/module syntax validation remains a receiving-project
sync/live check; no collection was installed to fill this gap.

Live installer/integration acceptance and formal project review remain separate;
this source change does not establish either result. Implementation commit:
`478db5076debda0d0b39d9969f90f3f0f28bf2f8` (public 0.3.0).


## Lean installer and native CaC source — recorded 2026-12-09 22:53 CET

The implementation follows the approved KISS baseline. Reuse the two native YAML
sequences that actually repeat: OLM installation for two operators and existing
Secret password reuse for three Secrets. Use native readiness waits; remove the
redundant cluster/catalog preflight and unused Route read. Share protected URI
TLS defaults and avoid re-authentication when the administrator email is already
correct. CA-file cleanup now also covers preparation failures. Keep Manual
InstallPlan behavior, operator-selected PostgreSQL, separate cleanup and account
separation unchanged.

Removed the unused standalone Hub-sync playbook and duplicate local EE inputs;
the receiving AAP's supplied EE and native project requirements remain the runtime
path. Automatic approval review rejected the bundled attempt to remove the old
encrypted runtime Vault because its recoverable configuration lacked explicit
deletion scope. That artifact remains byte-preserved; only the distinct unused
plaintext/code files were removed after a separate accepted review. The private
legacy capture also remains. No rejected action was retried through another
method.

Private CaC retains the established configuration/content importer style. Remove
one unused registry declaration and seven neutral export-default fields per job,
preserving all explicit security/launch settings and surveys. Restoring the pinned
role defaults reproduces the previous definitions. This does not reset unrelated
existing drift or delete a live registry credential.

The final 27 regressions passed in 108.311 seconds, exit 0, after certified
native authentication was selected, under the existing offline
Core 2.20.10 image (Python 3.12.15, Jinja 3.1.6). No network, host mounts, pulls,
installations or Vault inputs were used. New checks cover password selection and
CA preparation/cleanup failures. YAML/Python parsing and whitespace checks passed.
These are local fixture checks, not a deployed-installer or business-workflow
acceptance result. The ordinary ansible-lint executable is unusable in its
installed Python environment (No module named ansible); no tools were installed
or altered, and strict target lint/APME coverage is not claimed. Formal project
review remains separate and deferred.

Certified-first verification resolved the authentication choice: accessible
certified Hub metadata identifies the exact 6.0.0 authentication-module hash
`cfc41bc1a943ebedcb654ffe8f8375b266f59c696307ca1c882c1fc1d8aca85e`.
The public upstream 6.0.0 source, with only its documented downstream namespace
substitutions, matches it exactly. The certified module replaces the custom
OAuth request/token regex and uses already-present Python dependencies. A supplied
CA bundle must now trust both API discovery and OAuth endpoint chains; no CA
store or new credential source is installed. Earlier artifact inspection reached
a 302 then a 403 content response; that ACL was not retried or bypassed. The
separate accessible metadata/public-source proof established the module choice.

Added the small native `tests/verify_deployment.yml` for actual deployed login,
authenticated identity and credential-type reads. It passed syntax checking in
the same target Core 2.20.10 image (exit 0), but has not run against a live instance.
No business workflow, full browser SSO or AAP execution result is claimed.
The installer keeps the existing profile API contract; the test uses the separately
documented authentication identity endpoint, without a speculative fallback.

Removed the unused secure_logging survey choice after confirming no production
task reads it. Sensitive output remains protected unconditionally. Parsed YAML
comparison confirms this removal preserves every other survey field, including
both password questions. This is separate from the seven neutral defaults.

The backend credential-host field and actual new module execution remain live
verification gaps. No live target/account/role configuration is claimed.
Implementation: public `09fd244` (0.2.0), paired private `698add7` (0.5.0).
These identify source delivery, not deployed acceptance.


## Defer demo workflow deployment; continue the lean installer — recorded 2026-12-09 22:46 CET

The user deferred deployment of the three Orchestrator demo workflows, then
explicitly authorized starting the lean deployment Ansible rewrite. Workflow
AI/ticket connections, their exact template grants and deployed workflow tests
are deferred with that work. The AI provider/model remains undecided and is not
an installer blocker. ServiceNow remains selected for incident tickets.

The installer decisions are settled: disposable external OpenShift, separately
launched deployment template, protected cluster launch inputs, verified TLS,
limited execution identity, operator-selected PostgreSQL and separate SSO cleanup.
Keep the existing stable subscriptions with Manual, deployment-time InstallPlan
approval; exact version pinning is not adopted. Live verification needs a target
later and does not prevent source preparation now.

The user also required the established CaC style used by the other rewritten
projects and reiterated KISS, clarity, readability, necessity and certified then
community then direct implementation. Apply the existing native CaC/importer
pattern; do not introduce a new configuration architecture or framework.
These are scope decisions and ongoing source work, not completed live delivery.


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


## Preserve repository-only continuation and deferred workflow contracts — 2026-12-11 18:15 CET

The user required owning Git repositories plus established protected inputs to
supply project understanding/recreation/continuation, without restoring chats or
the previous Beads database and without a shared Dolt service (2026-12-11; exact
original message time unavailable). Beads remains the live tracker. This
supersedes any shared-Dolt dependency as a project recovery baseline; it does not
remove existing records or install/remove a service. Documentation delivery is
separate from an actual fresh-agent recreation test, which remains unperformed.

Recovered missing detail: on 2026-12-08 at 20:37:46 CET the user selected all three
workflow proposals just explained in the project conversation: CVE response,
incident remediation and self-service VM, each with human approvals. The agreed
sequences and current dependency/input gaps now live in TODO.md. The user deferred
workflow deployment on 2026-12-09 at 22:37:57 CET. This narrows the active delivery
to the installer; no workflow/grant/model work is resumed by these records.
ServiceNow was selected at 22:35:29 CET and operator-selected PostgreSQL at
22:34:03 CET that day. Original message timestamps support these times; earlier
entries' rounded note times are preserved. AI service/model remains unselected.

The user selected the limited account at 2026-12-09 20:52:34 CET and retained
separate cleanup at 21:02:34 CET. The later demo certificate exception was decided
at 2026-12-11 00:10:53 CET, superseding mandatory verification only for this
project. These resolve earlier proposals; none supplies reusable native permission.
Manual stable subscriptions/current-InstallPlan approval are retained source
behavior, not an exact-version freeze. No new database/operator policy is chosen.

Source-backed deduction from the existing AutoDeploy content playbook and private
catalog: applying this use case creates AAP objects, not a cluster or application
installation. README/documentation now distinguish active private CoP trees from
the legacy encrypted capture and preserve the separate administrator, execution,
SCM, Vault and API access purposes. References appear in continuation guidance.

Compatibility finding, not a selected redesign: current official 2026.8 online
requirements describe execution-plane database/Secret inputs absent from this
installer's historical three-database CR. Exact installed operator/database
versions were not captured in the accepted run receipt. Reconcile the selected
operator schema before a fresh recreation; do not infer failure of the earlier
scoped tests or silently add a database/image pin. Existing Host-field schema,
builder authorization, business workflows and browser SSO gaps remain bounded.

Review used current published source, applicable live project records and bounded
relevant local Codex/Claude conversation messages. Imported instruction text,
Guardian role references and unrelated host campaigns are not project decisions.
No code/version/input changes or live AAP/OpenShift/Orchestrator calls occurred.
Documentation implementation: `8c4a363ecf8ee7502b764e182d57b9d9068b9510`.
Validation: Markdown-only scope, local links/anchors, added-text privacy scan and
Git whitespace checks passed. No live verification was run for these docs.
No formal review or complete recreation acceptance is claimed.
