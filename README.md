# Automation Orchestrator Deployment

## AAP labels (0.3.1)

The project label is `orchestrator`, replacing `orchestrator-autodeploy`.
Its own private companion 0.7.1 declares the label on both job templates and
records the owned inventory's desired association for the AutoDeploy label-only
post-apply step. The pinned certified inventory module does not accept a labels
parameter. These metadata changes launch neither the installer nor cleanup and
do not resume the deferred business workflows. Source label checks and deployed
label readback are separate from the historical installer acceptance below.


Source version **0.3.1**: lean installer source, demo TLS defaults and separate AAP
execution credentials. Installer, core authenticated application checks and one
approved repeat run passed on the selected disposable lab on 2026-12-11 (CET).

The installer reuses native YAML tasks for operator installation and stable
passwords, waits through the Kubernetes modules, and uses the receiving AAP's
supplied runtime. Scope decisions and verification gaps are recorded in [design decisions](design_decisions_history.md#wf7-scope-and-review-checkpoint--2026-12-09-1946-cet).
Deployment of the three demo workflows, their AI/ticket connections and final
template grants is deferred by the user. ServiceNow remains selected for incident
tickets; the AI provider/model is undecided. These choices do not block the
installer rewrite. The separate execution-credential path is prepared in source.

The approved execution policy uses a dedicated AAP service account with Execute
access only to the templates used by those workflows. Account configuration
belongs in the private companion. The selected test account and native credential
were applied and read back; the application integration references the separate
execution credential. Exact demo-template grants and workflow execution remain
deferred.

Deploys Automation Orchestrator on OpenShift via OLM, with CloudNativePG for PostgreSQL and
optional AAP integration.

**Full documentation: [documentation.md](documentation.md)** — variables, API reference, gotchas,
known gaps, [validation history](documentation.md#validation-history). [PLAN.md](PLAN.md) is the
original design plan and is historical only.

Read [Continuation and recreation](documentation.md#continuation-and-recreation) for
repository ownership, compatibility limits and the next safe step. The approved
workflow sequences, deferred AI selection and acceptance conditions are in
[TODO.md](TODO.md), including source record IDs and the 2026-12-13 necessity
estimates. That backlog can be understood without the old Beads database;
current ownership and authorization must still be checked when work resumes.

The explicit-target Core 2.20 deployment passed on OpenShift 4.21 on 2026-11-13,
including ready application/database state, trusted public route, protected API
login, AAP identity-provider registration and an available AAP integration. Native
workflow execution and human browser SSO are separate acceptance checks. See
[Validation history](documentation.md#validation-history).

## Prerequisites

- OpenShift 4.14+ with the `redhat-operators` and `certified-operators` CatalogSources
- AAP 2.7+, reachable from the OCP cluster on port 443
- A default StorageClass that can provision a 10Gi RWO volume for PostgreSQL
- OCP cluster-admin credentials (provided at launch via job template survey)
- The receiving AAP's approved Core 2.20 execution environment, including the
  Kubernetes Python client and jsonpatch, plus its existing certified Hub credentials
  for normal project requirements

PostgreSQL is provisioned as a **single-instance CloudNativePG cluster — no HA, and not supported
by Red Hat**. This is a demo deployment. See
[Supported versions](documentation.md#supported-versions).

## Files

| File | Purpose |
|------|---------|
| `deploy-automation-orchestrator.yml` | Main playbook — operators, PG, CR, AAP integration |
| `cleanup-aap-orchestrator.yml` | Cleanup playbook — removes Orchestrator OAuth2 apps from AAP |
| `vars/main.yml` | Default variables |
| `vars/vault.yml.example` | Optional encrypted launch-input template; never loaded implicitly |
| `tasks/validate-aap-target.yml` | Shared validation of the explicitly selected AAP target |
| `tasks/install-operator.yml` | Shared OLM lifecycle for the two selected operators |
| `tasks/ensure-secret.yml` | Reuse existing passwords and create missing Secrets |
| `tests/test_aap_target.py` | Local HTTPS tests for target selection and cleanup failure handling |
| `tests/verify_deployment.yml` | Repeatable functional checks against an authorized deployed instance |
| `design_decisions_history.md` | Decisions and implementation commit references |
| `collections/requirements.yml` | Pinned OpenShift/Kubernetes collections installed by normal AAP project sync |
| `documentation.md` | Full documentation |
| `TODO.md` | Future project work |
| `PLAN.md` | Original design plan (historical) |

## Usage

### 1. Use the receiving AAP's configured execution environment

The CaC importer binds this project to the receiving AAP's approved Core 2.20
runtime with the Kubernetes Python client and jsonpatch. Collections are supplied
through `collections/requirements.yml`: `redhat.openshift` 6.0.0 and
`kubernetes.core` 6.6.0. Normal project sync obtains them through the organization's
existing certified Hub credentials. No additional image, credential or manual
package installation is introduced by this project.

For a separately managed CLI runtime, ensure those Python dependencies and
collections are already available before running the playbook.

### 2. Provide the intended AAP at launch

The playbooks no longer read the repository's `vars/vault.yml`. For AAP integration, supply
`aap_gateway_url`, `aap_admin_username`, and `aap_admin_password` together through a password
survey, credential injection, or an explicitly selected encrypted variables file. Omit all three
(or leave all three empty) to deploy Orchestrator standalone.

Keep these administrator inputs for SSO setup only. Also attach the existing
native **Red Hat Ansible Automation Platform** credential type containing the
limited execution account. The playbook reads its protected
`CONTROLLER_USERNAME` and `CONTROLLER_PASSWORD` values; its `CONTROLLER_HOST`
must match the selected AAP origin. Protected CLI inputs may instead supply
`orchestrator_aap_execution_username` and `orchestrator_aap_execution_password`.
There is no fallback to the SSO administrator. Missing execution credentials or
a mismatching native credential host stop deployment before OpenShift changes.

The target must be an HTTPS origin, for example `https://aap.example.com`. It must be reachable
and trusted by the OpenShift pods; an internal URL works when the cluster can reach and resolve it.
The demo certificate-verification default is `false`, as explained below.
Cleanup also accepts `aap_ca_path` for a private CA
file in the execution environment. That file does not install trust into Orchestrator pods.

For CLI use, copy `vars/vault.yml.example` outside this checkout, add the desired launch inputs,
and encrypt the copy with `ansible-vault`. Do not put passwords into shell arguments.

### 3. Deploy Orchestrator

```bash
ansible-playbook deploy-automation-orchestrator.yml --ask-vault-pass \
  -e @/path/to/launch.vault.yml
```

The encrypted launch file must also supply `ocp_api_url` and `ocp_admin_password`.

The certified `redhat.openshift.openshift_auth` module obtains the OCP API token
at runtime through OAuth discovery and the challenging-client flow — no manual
`oc login` needed.

`ocp_admin_username` defaults to `admin`; pass it explicitly if the cluster's cluster-admin account
is named differently.

The route hostname is derived from the API URL automatically. **That derivation assumes the
demo.redhat.com (RHPDS) URL convention** — `https://api.<cluster>.<domain>:6443` with apps on
`*.apps.<cluster>.<domain>`. On a cluster that does not follow it, pass `orchestrator_route_host`
explicitly. See [Route hostname derivation](documentation.md#route-hostname-derivation).

Authentication and deployment results are always protected, including token facts and Kubernetes Secret responses. The deployment summary
does not print the generated administrator password; retrieve it through the authorized
OpenShift Secret access described in the product documentation.

The owner-selected demo baseline sets `orchestrator_validate_certs: false`.
Deployment, cleanup and the deployed functional check keep HTTPS encryption but
skip server certificate verification, including the Orchestrator-to-AAP settings.
No cluster CA lookup or additional survey answer is required. This is the explicit
demo security exception; it does not change any other project's TLS settings.

Set `orchestrator_validate_certs: true` explicitly when verification is wanted.
Only in that mode, `ocp_ca_bundle` can supply a trusted PEM bundle through protected
launch variables. Native authentication and Kubernetes requests use the same
owned temporary CA file, removed on success or failure; it must trust both API
and discovered OAuth chains. `orchestrator_ca_path` and `aap_ca_path` can name
existing trusted CA files in the runtime for Orchestrator and cleanup requests.
Without those files, verification uses normal system trust. The default demo path
does not stage an unused API CA bundle.

### Running as an AAP Job Template

1. **Project**: Create a project pointing at this repo. Enable `scm_update_on_launch: true` so the
   playbook always runs the latest version.
2. **Execution Environment**: Use the receiver's configured Core 2.20 runtime and
   the organization's existing certified Hub credentials as described above.
3. **Inventory**: Create an inventory with a single `localhost` host. Set
   `ansible_connection: local` as a host variable (the playbook also sets `connection: local`, so
   any inventory works).
4. **Job Template**: Create a job template using the project, EE, inventory, and
   `deploy-automation-orchestrator.yml` as the playbook.
5. **Survey or credential injection**: Provide `ocp_api_url` and `ocp_admin_password`, plus
   `ocp_admin_username` when it differs from `admin`. For AAP integration, also provide
   `aap_gateway_url`, `aap_admin_username`, and `aap_admin_password`; use password fields for
   passwords. Leave all three AAP inputs empty for a standalone deployment.
6. Attach a Vault credential only if you explicitly load a launch-time Vault file. The old
   repository `vars/vault.yml` no longer selects the target or requires a credential.
7. For AAP integration, attach the native AAP credential for the limited execution
   account. The private companion prepares this attachment separately from the
   SSO administrator survey inputs. Importing the companion does not deploy Orchestrator.

### Cleanup between deployments

When tearing down an OCP cluster and redeploying to a new one, the Orchestrator `setup_aap_oidc`
step will fail because the OAuth2 app ("Syntara") from the old cluster still exists on AAP. Run the
cleanup job template first:

- **Playbook**: `cleanup-aap-orchestrator.yml`
- **Inputs**: The same explicit AAP URL and admin credentials, plus
  `aap_cleanup_application_names`, a list of exact application names (for example `["Syntara"]`).
  A survey textarea can provide the list as YAML or JSON.
- **What it does**: Deletes only uniquely matched names on that target. Duplicate or unexpected
  matches stop cleanup before application deletion. It uses a temporary Gateway token and revokes
  it on success or failure; it never searches by substring.
- **When to run**: Before deploying Orchestrator to a new OCP cluster, or after tearing down an old
  deployment

There is deliberately no OCP-side teardown playbook — the demo cluster is disposable and gets
destroyed and re-requested rather than cleaned up. See
[Cleanup and teardown](documentation.md#cleanup-and-teardown).

## What it does

1. Validates launch inputs and authenticates with the certified OpenShift module.
2. Installs the two selected operators through one shared Manual-approval sequence.
3. Reuses existing passwords or creates the three missing OpenShift Secrets.
4. Creates the PostgreSQL databases and waits for native readiness.
5. Creates the AutomationOrchestrator instance and waits for readiness.
6. Optionally configures AAP SSO and its separate limited execution credential.
7. Reports the route and removes any temporary CA file, including on failure.

Step-by-step detail, expected pods and verification steps are in
[documentation.md](documentation.md#what-the-playbook-does).

## Idempotency

One same-source, same-input, same-target repeat passed with zero changed tasks.
That result does not guarantee a repeat against a changed catalog or target.
Secrets use a check-before-create pattern (passwords generated
only on the first run); identity provider, credential and integration are each checked via the
Orchestrator REST API before POST. Operator versions are not yet fixed: the old
installer can approve an available InstallPlan during a repeat run. This
existing behavior is retained; no exact version pin is selected.
An existing AAP identity provider or integration for a different URL stops the run rather than
silently retaining the old target. Rebinding an existing Orchestrator is a separate migration.

## Known gaps

The user selected operator-managed PostgreSQL version selection. The Cluster
keeps no explicit image pin; this is the approved behavior, not an open choice.
The retained credential payload omits a separate AAP Host input described in
the product documentation. The selected installation accepted it and preserved
the credential/integration reference; that does not establish compatibility with
every 2026.8 backend schema or actual business-job execution. Inspect the selected
backend schema before adapting this payload for another operator release.
The three WF7 workflows, final permission grants and deployed workflow tests
remain incomplete. See [Known gaps / TODO](documentation.md#known-gaps--todo)
for earlier implementation limitations.


### Native modules and necessary direct calls

OpenShift resources use the pinned `redhat.openshift` and `kubernetes.core`
modules. Shared operator/Secret task files remove repeated YAML; there is no
custom runtime Python, plugin, wrapper or role framework.

Orchestrator configuration uses its API because the selected OpenShift
collections do not manage that application. Cleanup retains exact-name lookups,
ambiguity checks and temporary-token revocation. The checked certified
`ansible.platform.application` 2.7.20260930 implementation requires an
organization, chooses the first name match and can treat lookup exceptions as
already absent. It is not a behavior-equivalent replacement for these cleanup
checks. See [the lookup implementation](https://github.com/ansible/ansible.platform/blob/v2.7.20260930/plugins/plugin_utils/manager/platform_manager.py)
and [action error handling](https://github.com/ansible/ansible.platform/blob/v2.7.20260930/plugins/action/base_action.py).

OpenShift login now uses certified `redhat.openshift.openshift_auth` 6.0.0.
Its [upstream source](https://github.com/openshift/community.okd/blob/6.0.0/plugins/modules/openshift_auth.py),
with the [documented downstream namespace substitutions](https://github.com/openshift/community.okd/blob/6.0.0/ci/downstream.sh),
matched the exact certified Hub file checksum. It handles OAuth discovery, CSRF
and CA validation. Its Python dependencies are already in the supplied EE.
Collection synchronization and execution passed on the selected test target; a
fresh destination still needs its own synchronization and acceptance checks.

The existing `postInitApplicationSQL` creates the extra Temporal databases during
CNPG bootstrap. Keeping that operator-native bootstrap avoids another database
client, collection or connection path. Its password is generated from letters
and digits and comes from the reused Secret. It is not executed again on an
already initialized database. No custom runtime helper is introduced.

## Validation

With Ansible, Python, and OpenSSL already available:

```bash
python3 -m unittest discover -s tests -v
ANSIBLE_LOCAL_TEMP=/tmp/orchestrator-ansible-local ansible-playbook --syntax-check -i localhost, cleanup-aap-orchestrator.yml
```

The tests start local HTTPS API doubles and run actual Ansible tasks. They check
self-signed endpoint access under the demo default, explicit verified-mode rejection
and trusted CA handling, target selection, exact matching, cleanup failures and
token revocation, separate SSO/execution credentials, credential-ID reuse, HTTPS
preflight rejection and protected output. They do not
contact AAP, Orchestrator or OpenShift. These tests do not establish acceptance
of the deployed Orchestrator credential schema or any complete WF7 workflow.

Test-only Python supplies the HTTPS endpoints and captures requests. Native
Ansible drives the actual tasks under test; it does not provide an HTTP mock
server. The fixture uses the Python standard library, existing PyYAML and
OpenSSL, adds no deployed component, and is verified by the test command above.

### Functional check against a deployed instance

Use an authorized Orchestrator 2026.8 instance and the approved Ansible runtime.
Provide `orchestrator_url` (HTTPS origin) and `orchestrator_admin_password` through
an explicitly selected encrypted input file outside Git; use the existing
selected Vault credential source. It uses the same demo TLS default. For an explicit
`orchestrator_validate_certs: true` run, optional `orchestrator_ca_path` names a
trusted PEM file already present in the runtime. Never put passwords in shell arguments.

```bash
ansible-playbook -i localhost, tests/verify_deployment.yml -e @/secure/verification.vault.yml
```

This creates a normal login session, verifies the returned administrator identity
through the documented `/api/v1/auth/me` endpoint and reads managed credential
types. It changes no business data and is safe to repeat. Native assertions fail
the command with a nonzero exit; success ends with a sanitized `PASS` message.
HTTPS, redirect limits and secret-bearing output protections are retained. This identity endpoint
is separate from the installer's existing `/users/me` profile operation.

The unchanged verifier passed against the actual deployed application after the
initial installation and again after the approved repeat on 2026-12-11 (CET).
The initial installer completed in 256.341 seconds (54 OK, 9 changed, no failures).
The repeat completed in 36.182 seconds (47 OK, zero changed, no failures); all
recorded owned resource identities, all three Secret identities and values, and
the single integration, execution credential and identity provider were preserved.
Independent reads confirmed readiness, the integration credential reference and
the selected AAP origins, with no duplicate objects. Secret comparisons remained
private; no secret values or hashes were published.

These checks cover installer behavior, core authenticated application access and
repeat preservation. They do not prove browser SSO, AAP business-job execution,
the deferred three demo workflows or formal review acceptance. The application
masks the execution username, so application readback alone cannot prove it.
