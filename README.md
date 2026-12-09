# Automation Orchestrator Deployment

Source version **0.0.1**: limited-account preparation. The full WF7 rewrite
and its deployed acceptance remain incomplete.

WF7's lean rewrite is under review. The installer documented below is the
existing implementation; the approved rewrite scope and pending decisions are
recorded in [design decisions](design_decisions_history.md#wf7-scope-and-review-checkpoint--2026-12-09-1946-cet).
The three new demo workflows and their final template grants are not implemented
yet. The separate execution-credential path is prepared in source.

The approved execution policy uses a dedicated AAP service account with Execute
access only to the templates used by those workflows. Account configuration
belongs in the private companion. Account application, role grants and live
verification remain pending.

Deploys Automation Orchestrator on OpenShift via OLM, with CloudNativePG for PostgreSQL and
optional AAP integration.

**Full documentation: [documentation.md](documentation.md)** — variables, API reference, gotchas,
known gaps, [validation history](documentation.md#validation-history). [PLAN.md](PLAN.md) is the
original design plan and is historical only.

Future work is recorded in [TODO.md](TODO.md), including the live workflow
visualization backlog item.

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
| `sync-collections.yml` | Historical Hub preparation playbook; not launched when the required certified versions are already available |
| `vars/main.yml` | Default variables |
| `vars/vault.yml.example` | Optional encrypted launch-input template; never loaded implicitly |
| `tasks/validate-aap-target.yml` | Shared validation of the explicitly selected AAP target |
| `tests/test_aap_target.py` | Local HTTPS tests for target selection and cleanup failure handling |
| `design_decisions_history.md` | Decisions and implementation commit references |
| `collections/requirements.yml` | Pinned OpenShift/Kubernetes collections installed by normal AAP project sync |
| `execution-environment/requirements.yml` | Matching retained builder/sync input; runtime uses native project requirements |
| `execution-environment/execution-environment.yml` | EE base image reference |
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
AAP certificate validation defaults to `true`. Cleanup also accepts `aap_ca_path` for a private CA
file in the execution environment. That file does not install trust into Orchestrator pods.

For CLI use, copy `vars/vault.yml.example` outside this checkout, add the desired launch inputs,
and encrypt the copy with `ansible-vault`. Do not put passwords into shell arguments.

### 3. Deploy Orchestrator

```bash
ansible-playbook deploy-automation-orchestrator.yml --ask-vault-pass \
  -e @/path/to/launch.vault.yml
```

The encrypted launch file must also supply `ocp_api_url` and `ocp_admin_password`.

The playbook automatically obtains an OCP API token at runtime using the OAuth
`openshift-challenging-client` flow (with `X-CSRF-Token` header required by OCP 4.21+) — no manual
`oc login` needed.

`ocp_admin_username` defaults to `admin`; pass it explicitly if the cluster's cluster-admin account
is named differently.

The route hostname is derived from the API URL automatically. **That derivation assumes the
demo.redhat.com (RHPDS) URL convention** — `https://api.<cluster>.<domain>:6443` with apps on
`*.apps.<cluster>.<domain>`. On a cluster that does not follow it, pass `orchestrator_route_host`
explicitly. See [Route hostname derivation](documentation.md#route-hostname-derivation).

Keep `secure_logging: true` for deployments. Authentication and deployment results are
protected, including token facts and Kubernetes Secret responses. The deployment summary
does not print the generated administrator password; retrieve it through the authorized
OpenShift Secret access described in the product documentation.

The deployment survey includes a required **Disable TLS verification** choice,
defaulting to **No**. No, or an omitted CLI answer, verifies the OpenShift API,
OAuth, Orchestrator API and AAP integration certificates. An explicit **Yes** skips
those certificate checks for that one deployment; HTTPS encryption and protected
logging remain enabled. Legacy verification flags cannot silently override No.
Never save Yes in the job template's extra variables or change the CaC default.
Each deployment against unverified endpoints must explicitly select Yes again.
For CLI launches, quote `disable_tls_verification: 'Yes'` in protected launch
variables. AAP can serialize the choice as a genuine boolean; true/false retain
the Yes/No meanings. Lowercase strings, numbers and other values are rejected.

For a cluster API signed by its own CA, supply the trusted PEM bundle as `ocp_ca_bundle`
in the protected launch variables. The playbook writes it to a temporary execution-environment
file, passes that file to the native Kubernetes modules, and removes it on success or failure.
For a privately signed Orchestrator route, `orchestrator_ca_path` can name its trusted CA
file already available inside the execution environment. Obtain CA material from the cluster
administrator or an authenticated trusted source; never treat an unverified downloaded
certificate as established trust.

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

1. Validates OCP version and CatalogSources
2. Installs CloudNativePG operator (Manual approval) in `cnpg-system`
3. Creates PG secrets (generates passwords on first run, reads existing on re-run)
4. Creates CloudNativePG Cluster with `orchestrator`, `temporal`, and `temporal_visibility`
   databases
5. Installs Orchestrator operator (Manual approval) in `automation-orchestrator`
6. Creates AutomationOrchestrator CR pointing at CloudNativePG
7. (Optional) Changes local admin email to avoid OIDC collision, configures OIDC identity provider
   and AAP integration via Orchestrator REST API

Step-by-step detail, expected pods and verification steps are in
[documentation.md](documentation.md#what-the-playbook-does).

## Idempotency

Re-running the playbook is safe. Secrets use a check-before-create pattern (passwords generated
only on the first run); identity provider, credential and integration are each checked via the
Orchestrator REST API before POST. Operator versions are not yet fixed: the old
installer can approve an available InstallPlan during a repeat run. The WF7
operator-update policy remains undecided.
An existing AAP identity provider or integration for a different URL stops the run rather than
silently retaining the old target. Rebinding an existing Orchestrator is a separate migration.

## Known gaps

The PostgreSQL image version remains unpinned. The official 2026.8 credential
documentation also requires an AAP Host input, which the old credential payload
does not supply. Its exact API input identifier needs verification against the
deployed credential-type schema before credential acceptance can be claimed.
The three WF7 workflows, final permission grants and deployed workflow tests
remain incomplete. See [Known gaps / TODO](documentation.md#known-gaps--todo)
for earlier implementation limitations.

## Validation

With Ansible, Python, and OpenSSL already available:

```bash
python3 -m unittest discover -s tests -v
ANSIBLE_LOCAL_TEMP=/tmp/orchestrator-ansible-local ansible-playbook --syntax-check -i localhost, cleanup-aap-orchestrator.yml
```

The tests start local HTTPS API doubles, trust their generated test certificates,
and run actual Ansible tasks. They check target selection, exact matching,
cleanup failures and token revocation, plus separate SSO/execution credentials,
credential-ID reuse, preflight rejection and protected output. They do not
contact AAP, Orchestrator or OpenShift. These tests do not establish acceptance
of the deployed Orchestrator credential schema or any complete WF7 workflow.

Test-only Python supplies the HTTPS endpoints and captures requests. Native
Ansible drives the actual tasks under test; it does not provide an HTTP mock
server. The fixture uses the Python standard library, existing PyYAML and
OpenSSL, adds no deployed component, and is verified by the test command above.
