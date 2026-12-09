# Automation Orchestrator — Documentation

Deploys Red Hat Ansible Automation Orchestrator on OpenShift via OLM, with CloudNativePG for
PostgreSQL and AAP wired in as an OIDC identity provider and an automation integration.

Everything here describes the deployment **as built**. The original design plan is in
[PLAN.md](PLAN.md) — it is a historical planning artifact and several of its decisions were
superseded during implementation. This file is the current truth.

---

## Supported versions

From the Red Hat 2026.8 documentation (`automation-orchestrator-install`, `automation-orchestrator-plan`):

| Component | Supported version |
|---|---|
| OpenShift Container Platform | 4.14 or later (x86_64 and ARM64) |
| Ansible Automation Platform | 2.7 or later, reachable on port 443 |
| PostgreSQL | 15 |

No elevated cluster permissions are required beyond what OLM operator installation needs.

**CloudNativePG is not supported by Red Hat.** The install guide describes it as provided "for
convenience and prototyping" and directs support questions to the upstream CloudNativePG
partners. It is used here because this is a demo deployment. A production deployment brings its
own PostgreSQL 15 instance and skips the entire CNPG section.

---

## Architecture

```
 KVM host
   |
   +-- AAP VM (AAP 2.7 containerized) <--- automation gateway on port 443
   |
   +-- managed host VMs

 OCP cluster (remote, demo.redhat.com / RHPDS on AWS)
   |
   +-- cnpg-system namespace
   |     +-- CloudNativePG operator (OLM, certified-operators, channel stable-v1)
   |
   +-- automation-orchestrator namespace
         +-- Orchestrator operator (OLM, redhat-operators, channel stable)
         +-- AutomationOrchestrator CR
         +-- CloudNativePG Cluster (orchestrator-pg)
         +-- PostgreSQL secrets (generated on first run)
```

The only cross-cluster link is Orchestrator → AAP gateway over HTTPS/443. Nothing connects
inbound from AAP to OCP, so AAP does not need to be reachable from the internet in the inbound
direction — but it **does** need to be reachable *from* the OCP pods.

---

## Prerequisites

- OpenShift 4.14+ with the `redhat-operators` and `certified-operators` CatalogSources present
  (the playbook asserts both).
- A default StorageClass able to provision a 10Gi RWO volume for the PostgreSQL cluster
  (`cnpg_storage_size`). Red Hat's own template defaults to 5Gi; 10Gi is used here for headroom.
- The receiving AAP's approved Core 2.20 runtime with the Kubernetes Python client
  and jsonpatch, plus its existing certified Hub credentials for native collection requirements.
- Explicit AAP target credentials at launch when integration is requested. The repository
  `vars/vault.yml` is no longer loaded; attach a Vault credential only for an explicitly selected
  encrypted launch file.

### CloudNativePG channel caveat

`cnpg_channel` defaults to `stable-v1`. This was validated on the OCP 4.21 catalog used by
demo.redhat.com. The channel name is a property of the catalog, not of the Orchestrator, so on an
older cluster the certified catalog may publish `cloudnative-pg` under `stable` instead. If
operator installation fails with `no operators found in channel stable-v1 of package
cloudnative-pg`, override `cnpg_channel`.

### AAP containerized EE storage

AAP containerized uses its own podman storage root (`~/aap/containers/storage`), separate from the
interactive user's storage. An image pulled or built as the interactive user is invisible to AAP's
receptor. Copy it across:

```bash
podman save registry.redhat.io/ansible-automation-platform-27/ee-supported-rhel9:latest \
    | podman --remote load
```

Then register the EE in AAP with pull policy `Never`.

---

## Variables

### Provided at launch (job template survey)

| Variable | Required | Notes |
|---|---|---|
| `ocp_api_url` | yes | e.g. `https://api.cluster-xyz.dyn.redhatworkshops.io:6443` |
| `ocp_admin_password` | yes | survey password field, stored as `$encrypted$` |
| `ocp_admin_username` | no | defaults to `admin`. Override if the cluster's cluster-admin account is named something else — otherwise token acquisition fails with a bare 401. |

OCP credentials are supplied at launch through a password survey or an explicitly loaded encrypted
variables file outside this repository. The playbook exchanges them for an API token at runtime
via the OCP OAuth `openshift-challenging-client` flow.

### AAP target provided at launch

| Variable | Notes |
|---|---|
| `aap_gateway_url` | HTTPS origin reachable and resolvable from OpenShift. Supply together with both credentials; omit or empty all three for standalone deployment. No repository default selects a target. |
| `aap_admin_username` | Explicit username on the selected target; no admin username default. |
| `aap_admin_password` | Password on the selected target; use a password survey, secret credential injection, or an explicitly loaded encrypted variables file. |
| `aap_validate_certs` | Defaults to `true`, for AAP integration and cleanup. Ensure both the execution environment and Orchestrator pods trust the target certificate. |
| `aap_ca_path` | Optional trusted CA PEM file for cleanup requests; does not configure pod trust. |
| `aap_cleanup_application_names` | Cleanup only: nonempty list of exact, unique OAuth application names, or a YAML/JSON list entered in a survey textarea. Duplicate server-side names cause failure before any application deletion. |

Both playbooks validate the target before making changes. Deployment rejects existing AAP
identity-provider or integration settings that refer to a different AAP instead of silently
reusing them. Existing integration migration and credential rotation are separate operations.

### Route hostname derivation

`orchestrator_route_host` is derived automatically:

```
ocp_apps_domain       = ocp_api_url, with a literal "https://api." prefix
                        and a literal ":6443" suffix stripped
orchestrator_route_host = "orchestrator.apps." + ocp_apps_domain
```

**This form is built for demo.redhat.com (RHPDS) OCP instances**, whose API URLs are always
`https://api.<cluster>.<domain>:6443` with apps on `*.apps.<cluster>.<domain>`. Any cluster that
does not follow that convention — a different API hostname, a non-6443 port, a split apps domain —
will produce a wrong route host and the deployment will come up unreachable rather than failing
loudly. Set `orchestrator_route_host` explicitly as an extra var to bypass the derivation.

The same derivation builds the OAuth endpoint (`https://oauth-openshift.apps.<domain>`), so it has
to be right before anything else can work.

### Non-secret defaults (`vars/main.yml`)

`orchestrator_namespace`, `cnpg_namespace`, `orchestrator_channel`, `cnpg_channel`,
`orchestrator_operator_name`, `cnpg_operator_name`, `orchestrator_cr_name`, `cnpg_cluster_name`,
`cnpg_instances`, `cnpg_storage_size`, `pg_port`, `pg_ssl_mode`.

Deployment and the separate cleanup job always verify TLS certificates. There is
no survey opt-out. Legacy `disable_tls_verification`, `ocp_validate_certs`,
`orchestrator_validate_certs` and `aap_validate_certs` values cannot disable
verification. Orchestrator identity-provider and integration creation also keep
`insecure_skip_tls_verify` false.

For an OpenShift API
signed by a cluster CA, supply its trusted PEM bundle as `ocp_ca_bundle` through protected
launch variables. Native Kubernetes modules use a temporary CA file that is removed on
success or failure. `orchestrator_ca_path` optionally names an existing trusted CA file
inside the execution environment for a privately signed Orchestrator route. OpenShift
OAuth login uses system trust; `ocp_ca_bundle` applies only to Kubernetes API requests.
No certificate is trusted merely because it was received over an unverified connection.

`secure_logging` defaults to true. Authentication tasks and the complete deployment block
protect credential bodies, generated passwords, token facts and authenticated responses.
The summary contains no generated administrator password. Turning secure logging off is
an explicit diagnostic override that can expose credentials in AAP events; use synthetic
inputs for that mode, and keep it enabled for real deployments.

---

## What the playbook does

`deploy-automation-orchestrator.yml`, single play against `localhost`, in this order:

1. **Validate and authenticate** — assert `ocp_api_url` / `ocp_admin_password` are set, derive the
   apps domain and route host, obtain an OCP API token via the OAuth flow.
2. **Preflight** — assert OCP >= 4.14, assert both CatalogSources exist.
3. **CloudNativePG operator** — namespace, OperatorGroup, Subscription (`certified-operators`,
   channel `stable-v1`, Manual approval), approve the InstallPlan, wait for the deployment.
4. **Orchestrator namespace and secrets** — create the namespace; for each of
   `orchestrator-pg-credentials`, `temporal-pg-credentials` and `orchestrator-admin-password`,
   check whether the secret exists, generate a 32-character password only if it does not, and
   create it. On a re-run the existing passwords are read back instead.
5. **CloudNativePG Cluster** — create `orchestrator-pg` with `max_connections=200`, bootstrap the
   `orchestrator` database and create `temporal` / `temporal_visibility` plus the `temporal_user`
   role via `postInitApplicationSQL`. Wait for ready instances.
6. **Orchestrator operator** — OperatorGroup, Subscription (`redhat-operators`, channel `stable`,
   Manual approval), approve the InstallPlan, wait for the controller-manager deployment.
7. **AutomationOrchestrator CR** — point it at the CNPG service, the two database secrets, the
   derived route host and the generated admin password secret. Wait for `Ready=True`.
8. **Output** — print the route URL, admin user, admin password and PG host.
9. **AAP integration** (only when explicit AAP inputs have been validated) — authenticate to the Orchestrator
   API, change the local admin's email, re-authenticate, configure AAP as an OIDC identity
   provider via `setup_aap_oidc`, create the AAP health-check credential, create the AAP
   integration.

Note that the plan document describes a different ordering for steps 3–6. The order above is what
the playbook actually does and what works: the CNPG operator has to exist before its `Cluster` CR
can be admitted, and the secrets have to exist before the cluster bootstraps.

### Why the admin email gets changed

The Orchestrator CR creates a local `admin` user with email `admin@example.com`. If the AAP admin
has the same email, OIDC login fails with *"This email is already associated with an existing
account"* and SSO is dead. The playbook PATCHes the local admin to
`local-admin@orchestrator.internal` before setting up the identity provider.

Changing the email invalidates the current JWT — the token's email claim no longer matches the
user record, and every subsequent call returns `TOKEN_STALE`. The playbook therefore
re-authenticates immediately afterwards, and that re-auth is **unconditional**:
`ansible.builtin.uri` always reports `changed: false` for a PATCH, so a `when: ... is changed`
guard never fires. Guarding it looks correct on a re-run (where the email is already right) and
breaks every fresh deployment.

---

## Expected pods

After a successful deployment the `automation-orchestrator` namespace contains:

| Pod | Replicas |
|---|---|
| `orchestrator-backend` | 2 |
| `orchestrator-ui` | 2 |
| `orchestrator-worker` | 2 |
| `orchestrator-background-worker` | 1 |
| `orchestrator-redis` | 1 |
| `orchestrator-temporal` | 1 |
| `orchestrator-pg-1` | 1 (CloudNativePG managed) |

The PostgreSQL pod is named `<cluster>-<ordinal>`, so with `cnpg_cluster_name: orchestrator-pg`
and `cnpg_instances: 1` there is exactly one pod, `orchestrator-pg-1`. This is a **single-instance
PostgreSQL with no high availability** — adequate for a demo, not for anything else. Raising
`cnpg_instances` to 3 gives CNPG-managed replication.

The operator's own pod, `automation-orchestrator-operator-controller-manager`, also runs in this
namespace.

---

## Verification

1. Read the route URL and database host from the summary. Retrieve the administrator password through authorized OpenShift Secret access.
2. Open the route URL and log in as `admin`.
3. Confirm the **Log in with AAP** button is present — that means the identity provider was
   configured.
4. Log in via AAP SSO.
5. Confirm the AAP integration reports healthy in the Orchestrator UI.
6. Create a test workflow with a Job Execution node pointing at an AAP job template.

---

## Validation history

### 2026-11-13 — explicit-target Core 2.20 deployment

The normal imported deployment template succeeded against a newly selected
OpenShift 4.21.42 cluster in about four minutes and 38 seconds. This run explicitly
answered Yes to the then-supported Disable TLS verification survey; its default
was No. Version 0.1.0 removes that option. This older successful run does not
verify the mandatory-TLS change. Its public implementation was `3f0fc60`, with decision documentation
at `384279f`. Native project synchronization resolved the pinned certified
OpenShift/Kubernetes collections without another execution image.

Independent readback confirmed the Orchestrator custom resource Ready, a healthy
CloudNativePG cluster, ready running application pods and completed bootstrap
jobs. The public route passed normal certificate verification and returned HTTP
200. Protected administrator API login succeeded. The AAP identity-provider issuer
and automation integration pointed to the explicitly selected receiving AAP.
Orchestrator's native integration validation returned success and persisted
validation status available with no error. These establish both the deploying
controller-to-cluster path and Orchestrator-to-AAP connectivity.

Environment addresses, credentials and detailed operational receipts remain
outside public Git. No business workflow was run and no human browser SSO result
is claimed by this deployment verification.

### 2026-10-06 — after the repo/submodule reorganization

This directory used to live inside the `AAP-advanced-features` umbrella repo and became its own
repository, consumed by the umbrella as a submodule. That moved the AAP project root from
`AAP-advanced-features/` to this directory, which changed three things: the job template playbook
path lost its `automation-orchestrator/` prefix, `collections/requirements.yml` landed at the repo
root where project sync reads it (and failed the sync — see
[the current native collection requirements](#native-project-collection-requirements)),
and the umbrella's root `ansible.cfg` stopped applying.

A full deployment was run against a fresh cluster to confirm none of it broke the deployment:

| | |
|---|---|
| Deploy job | AAP job 1066, `ok=55 changed=13 failed=0 skipped=3`, 58 tasks, 476s |
| Cleanup job | AAP job 1069, `ok=5 failed=0` — deleted exactly the one `Syntara` app, left the three unrelated gateway OAuth apps alone |
| Revision | `8a686d7` |
| Cluster | OCP on demo.redhat.com |

Confirmed working end to end: project sync from the standalone repo, the root-relative playbook
path, vault decryption inside the new checkout, route-host derivation, both operators, the
generated PG secrets, the CloudNativePG cluster, the `AutomationOrchestrator` CR, and the whole
post-deploy REST sequence through to the AAP integration.

The missing `ansible.cfg` is a non-issue and does not need recreating. Its `collections_path` was
already inert under AAP — `ansible-runner` sets `ANSIBLE_COLLECTIONS_PATH`, and an environment
variable outranks `ansible.cfg` in Ansible's config precedence. The run resolved
`redhat.openshift` and `kubernetes.core` from the EE at `/usr/share/ansible/collections` as
intended. Its `[galaxy_server.pah]` block only ever affected sync-time resolution, and it held
placeholder values (`aap.YOURDOMAIN.tld`, `SET_VIA_AUTOMATION_HUB_UI`) — that has to be filled in
for real before the `ee-minimal-rhel9` switch, which is the only thing that would need it.

Two earlier attempts the same day (jobs 1059 and 1063) failed at **Obtain OCP API token** with
`Errno 111 Connection refused` against the `oauth-openshift.apps.*` route. That was the cluster
still coming up, not a regression — the API server answers on `:6443` well before the ingress
routers and the authentication operator finish rolling out. Poll
`https://oauth-openshift.apps.<domain>/healthz` for `ok` before launching against a newly
provisioned cluster.

---

## Idempotency

- **K8s secrets** — check-before-create. Passwords are generated on the first run only; on a
  re-run the existing values are read back out of the secrets, so the CR and the database stay
  consistent.
- **Operators** — OLM OperatorGroups, Subscriptions and InstallPlan approval are all idempotent.
- **Orchestrator objects** — identity provider, credential and integration are each preceded by a
  list call and skipped if a match already exists.
- **Admin email PATCH** — skipped when the email is already correct, but the re-auth that follows
  it runs unconditionally (see above).

---

## Cleanup and teardown

### AAP side — required between deployments

`cleanup-aap-orchestrator.yml` requires an explicit target URL, its admin credentials, and
`aap_cleanup_application_names`. It looks up each exact name using the selected Gateway's
`/api/gateway/v1/applications/` endpoint. Only zero or one exact match per name is accepted;
ambiguous, unexpected, or incomplete results stop the run before any application deletion.
It never follows a returned URL to another host.

AAP 2.7 authentication uses the documented Gateway flow: bootstrap a temporary write token
with username/password at `POST /api/gateway/v1/tokens/`, then use Bearer authentication for
application requests. An `always` task revokes that token even when a lookup or deletion fails.
The token and credential-bearing requests remain protected by `no_log: true`.

Run cleanup before deploying against a replacement OCP cluster when the previous OAuth app
still exists. The Orchestrator `setup_aap_oidc` endpoint continues receiving its supported
`admin_username` / `admin_password` inputs. No platform authentication settings are changed.

### OCP side — not automated, by design

There is no teardown playbook for the OCP resources. In this demo the cluster itself is disposable:
when a deployment is finished with, the whole demo.redhat.com cluster is destroyed and a new one is
requested. Removing the namespace, CRs and operators individually would be wasted effort. The only
thing that survives a cluster teardown is the AAP-side OAuth2 application, which is exactly what
the cleanup playbook exists to remove.

---

## Files

| File | Purpose |
|---|---|
| `deploy-automation-orchestrator.yml` | Main playbook — operators, PostgreSQL, CR, AAP integration |
| `cleanup-aap-orchestrator.yml` | Removes Orchestrator OAuth2 apps from AAP (run between clusters) |
| `sync-collections.yml` | Retained historical Hub preparation playbook; not launched by this deployment. Required certified versions are already available in the receiving Hub. |
| `vars/main.yml` | Non-secret defaults |
| `vars/vault.yml` | Legacy encrypted inputs; not loaded by either deployment or cleanup |
| `vars/vault.yml.example` | Optional launch-input template — copy outside the checkout and encrypt |
| `tasks/validate-aap-target.yml` | Shared explicit-target input validation |
| `tests/test_aap_target.py` | Local HTTPS behavior tests |
| `design_decisions_history.md` | Decision rationale and implementation commit references |
| `collections/requirements.yml` | Pinned native AAP project dependencies from the receiving Hub |
| `execution-environment/requirements.yml` | Matching optional builder/sync input, see below |
| `execution-environment/execution-environment.yml` | EE base image reference |
| `PLAN.md` | Original design plan (historical) |
| `PROMPT.md` | The implementation prompt used to build this |
| `documentation.md` | This file |

### Native project collection requirements

`collections/requirements.yml` is the runtime collection input. Normal AAP project
sync installs `redhat.openshift` 6.0.0 and `kubernetes.core` 6.6.0 through the
receiving organization's existing certified Hub credentials. Both exact versions
were verified in that Hub; both support Ansible Core >= 2.16, and OpenShift's
Kubernetes dependency is satisfied by the selected pin.

The earlier project omitted native requirements because its old stock supported
image bundled these modules and the old Hub lacked the packages. The current
approved shared Core 2.20 image supplies Python dependencies, and the receiving
Hub now supplies the collections. A local syntax check exposed the missing
collection group before deployment. No new image or credential is needed.

`execution-environment/requirements.yml` remains an aligned optional builder/sync
input. It does not replace native AAP project requirements. The old local builder
configuration is retained as historical setup, not run by this deployment.

## Running it

### As an AAP job template (the intended path)

1. **Project** — point at this repo, enable `scm_update_on_launch` so the playbook is always current.
2. **Execution environment** — `ee-supported-rhel9:latest`, pull policy `Never`, image already in
   AAP's podman storage.
3. **Inventory** — one `localhost` host with `ansible_connection: local`. The play also sets
   `connection: local`, so any inventory works.
4. **Job template** — project + EE + inventory + `deploy-automation-orchestrator.yml`.
5. **Survey or credential injection** — `ocp_api_url` (text) and `ocp_admin_password` (password).
   Add `ocp_admin_username` if needed. For AAP integration, supply `aap_gateway_url`,
   `aap_admin_username`, and `aap_admin_password` together. The last is a password field.
6. **Vault credential** — needed only if an explicitly loaded launch variables file is encrypted.
   The repository's legacy vault is not read.

Cleanup needs the same AAP inputs and an exact-name list in `aap_cleanup_application_names`.

### From the CLI

```bash
ansible-playbook deploy-automation-orchestrator.yml --ask-vault-pass \
    -e @/path/to/launch.vault.yml
```

Populate the encrypted launch file with OCP inputs and, when needed, the AAP target inputs.
Keep decrypted files outside Git. No password needs to appear in shell arguments.

Requires `redhat.openshift`, `kubernetes.core` and the `kubernetes` Python library locally.

---

## Key decisions (as built)

1. **Pure Ansible, no `oc` CLI, no shell, no manual UI steps.** The playbook has to be runnable as
   an AAP job template.
2. **`redhat.openshift.k8s` for mutations, `kubernetes.core.k8s_info` for queries.**
   `redhat.openshift` has no `k8s_info` module.
3. **Raw OLM rather than `aapctl`.** Red Hat's documented install path is the `aapctl` CLI, which
   would violate the no-CLI constraint. Installing the Subscriptions directly produces the same
   operators.
4. **Stock `ee-supported-rhel9`, no custom EE build.** AAP 2.7 gateway authentication prevents
   `ansible-galaxy` from pulling collections from PAH during project sync, so the collections have
   to be in the image. `ee-supported-rhel9` (~2.5GB) already has them. The plan originally called
   for a custom `ee-minimal-rhel9` build (~500MB) plus a PAH sync; that was abandoned.
5. **CloudNativePG for PostgreSQL** rather than an external database. Demo-appropriate only — Red
   Hat does not support CNPG.
6. **`setup_aap_oidc` rather than manual OAuth app creation.** The plan originally called for
   creating an OAuth application and a limited service account on AAP via `ansible.platform` and
   handing Orchestrator only a client ID and secret. The Orchestrator API turned out to expose a
   single endpoint that does the whole thing, so AAP admin credentials are passed once,
   transiently, and are not stored by Orchestrator. `ansible.platform` ended up unused.
7. **AAP admin credentials *are* stored** in Orchestrator's own credential store (encrypted at
   rest) for the integration health check. They come from explicit launch inputs.
8. **No secrets in git in plaintext.** AAP credentials come from explicit protected launch inputs; OCP
   credentials come from the survey; the OCP token is obtained at runtime; PostgreSQL and
   Orchestrator admin passwords are generated at runtime and live only in K8s secrets.
9. **No separate subscription manifest.** The Orchestrator operator is published in the
   `redhat-operators` catalog, which the cluster's own pull secret already covers, and the AAP
   subscription includes the Orchestrator entitlement. Nothing extra has to be uploaded.
10. **S3 file storage skipped.** With `spec.fileStorage` omitted, file uploads return HTTP 503.
    Not needed for the demo.
11. **LLM provider integration deferred.**

---

## Orchestrator REST API reference (reverse-engineered)

The Orchestrator REST API is underdocumented — the official guide shows UI field labels, not JSON
bodies. The API is Pydantic v2 with `extra="forbid"`, so any unknown field is rejected outright.
These schemas were recovered by reading the source inside the backend pod, at
`/opt/app-root/src/src/syntara/`.

### Authentication

```
POST /api/v1/auth/login
Body:     {"username": "admin", "password": "..."}
Response: {"access_token": "..."}
```

All later requests need `Authorization: Bearer <token>`.

### Current user

```
GET /api/v1/users/me
Response: 200 — the authenticated user, including id and email
```

Used to find the local admin's UUID before patching the email.

### Update a user

```
PATCH /api/v1/users/{id}
Body:     {"email": "local-admin@orchestrator.internal"}
Response: 200
```

Changing the email invalidates the caller's own JWT (`TOKEN_STALE`). Re-authenticate immediately.

### Identity provider — automatic AAP setup

```
POST /api/v1/identity_providers/setup_aap_oidc
Body:
  aap_url: string (required)
  organization: string (default "Default")
  admin_username: string (mutually exclusive with personal_access_token)
  admin_password: string (required with admin_username)
  personal_access_token: string (alternative to username/password)
  insecure_skip_tls_verify: bool (default false)
Response: 201 — IdentityProviderRead
```

Creates the OAuth2 application on AAP and configures the OIDC identity provider in Orchestrator in
one call. Source: `syntara/identity_providers/models/aap_setup.py` → `AAPOIDCSetupRequest`.

Returns `502 AAP_AUTHENTICATION_ERROR` ("AAP authentication failed. Check your admin credentials.")
when the AAP credentials are wrong. That is an Orchestrator-side error, not an AAP API error.

The deployment sets `insecure_skip_tls_verify` from its explicit per-run survey
answer. No keeps it false; Yes sets it true. For verified integration with a private
CA, configure the correct trust in the pods before integration.

### Identity provider — manual

```
POST /api/v1/identity_providers
Body:
  name: string (required)
  configuration:
    provider_type: "oidc"
    issuer_url: string
    client_id: string
    client_secret: string
    redirect_uri: string
    idp_type: "aap" | "generic"
    disable_tls_verify: bool
    scopes: string
    auto_discovery: bool
    allow_all_authenticated: bool
    aap_role_mapping_enabled: bool
    enable_rp_initiated_logout: bool
Response: 201
```

### Projects

```
GET /api/v1/projects
Response: {"resources": [...]}
```

Does **not** accept `?search=` — returns `422 Unknown query parameter(s): search`. List everything
and filter client-side. The default project is named `default`.

### Credentials

```
GET  /api/v1/credentials?project_id=<uuid>     # project_id IS accepted here
POST /api/v1/credentials
Body:
  name: string (required)
  credential_type_id: UUID (required)
  project_id: UUID (required)
  inputs: object (required — fields depend on the credential type)
Response: 201
```

Note the asymmetry with `/projects`: the credentials collection does filter server-side on
`project_id`, even though `/projects` rejects `search`. Query-parameter support is per-endpoint —
check before assuming.

Built-in credential types (`GET /api/v1/credential_types`):

| Type | Inputs |
|---|---|
| Ansible Automation Platform | `{username, password}` or `{oauth_token}` |
| LLM Provider | `{api_key}` |
| HTTP Bearer Token | `{token}` |
| HTTP Basic Auth | `{username, password}` |

### Integrations

```
POST /api/v1/integrations
Body:
  name: string (required)
  integration_type: "ansible_automation_platform" | "llm_provider" | "mcp_server" (required)
  management_credential_id: UUID (required for AAP and LLM, optional for MCP)
  configuration:
    integration_type: string (must match the top-level value — discriminator)
    base_url: string
    insecure_skip_tls_verify: bool
    allow_http: bool
    ca_certificate: string | null
  description: string | null
  enabled: bool (default true)
  scope: "global" | "project" (default "global")
  labels: object
  discovered_tools: list (MCP only)
  discovered_models: list (LLM only)
Response: 201
```

Source: `syntara/integrations/models/integration.py` → `IntegrationCreate`.

- Extra fields produce `"Extra inputs are not permitted"`.
- A missing credential produces `INTEGRATION_CREDENTIAL_REQUIRED`.
- The credential field is `management_credential_id` — not `credential_id`,
  `health_check_credential_id` or `connection_credential_id`, all of which the official docs imply.
- `integration_type` must appear **both** at the top level and inside `configuration`.
- The value is `ansible_automation_platform`, not `aap`.

### Conventions

- List responses use `resources` as the array key, not `results`. (The AAP gateway API, by
  contrast, uses `results` — `cleanup-aap-orchestrator.yml` correctly reads `results`.)
- POST bodies nest their settings under `configuration`, even where the docs show them flat.

---

## Known gotchas

**CloudNativePG channel is `stable-v1`.** Using `stable` fails with "no operators found in channel
stable of package cloudnative-pg". The Orchestrator operator itself does use `stable`.

**`kubernetes.core.k8s_info` must be fully qualified.** `redhat.openshift` ships `k8s` but no
`k8s_info`.

**`module_defaults` must use the group, not the FQCN.** `group/kubernetes.core.k8s` is correct;
listing `redhat.openshift.k8s` individually does not work, because `redhat.openshift` modules
redirect to `kubernetes.core` action plugins and `module_defaults` resolves by action plugin group.

**`module_defaults` must be block-level, not play-level.** The OCP API token is created mid-play by
the OAuth task. Play-level `module_defaults` are evaluated before any task runs, so
`api_key: "{{ ocp_api_token }}"` raises an undefined-variable error. Wrap the k8s tasks in a
`block:` and put `module_defaults` on the block.

**The OCP OAuth flow needs `X-CSRF-Token`.** Without the header, OCP 4.21+ answers the
`openshift-challenging-client` request with `401` and
*"A non-empty X-CSRF-Token header is required to receive basic-auth challenges"*. Any non-empty
value works.

**A cluster API can use a private CA.** Supply the trusted cluster CA through
`ocp_ca_bundle` for Kubernetes API requests. The public console and OAuth routes can
have a different, publicly trusted certificate chain from the API. OAuth login
uses the execution environment's system trust.

**`no_log` is mandatory on credential-bearing tasks.** AAP job events record
`invocation.module_args.body` verbatim, including plaintext passwords. The affected tasks are the
OCP OAuth request and token extraction, Orchestrator login and re-login, `setup_aap_oidc`, and
credential creation. Authentication and the entire deployment block use protected logging
by default, also covering registered token facts and Kubernetes Secret responses.

**Never set a block-level `vars:` default for a variable that may come from the vault.**
`aap_admin_username: "{{ aap_admin_username | default('admin') }}"` is a recursive template loop.
Use `{{ var | default('value') }}` inline in each task instead.

**AAP OAuth2 applications live at `/api/gateway/v1/applications/`.** Not
`/api/controller/v2/applications/` and not `/api/o/applications/` — both 404.

---

## Not automated

- OCP cluster provisioning (requested separately from demo.redhat.com).
- Pulling `ee-supported-rhel9` and loading it into AAP's podman storage.
- LLM provider integration.
- OCP-side teardown — deliberate, see [Cleanup and teardown](#cleanup-and-teardown).

---

## Known gaps / TODO

- **PostgreSQL version was not captured.** The `Cluster` definition sets no
  `imageName`, so deployment uses CloudNativePG's default. The successful deployment
  record confirms database health but does not state the actual PostgreSQL version.
  The [Orchestrator 2026.8 requirements](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/install-automation_orchestrator_system_requirements)
  specify PostgreSQL 15. The earlier claim that this deployment was unsupported
  was not established by runtime evidence; no database failure was observed.
  The user decided to retain operator-selected PostgreSQL. Do not add an explicit
  image pin. This resolves the earlier image-selection proposal; the historical
  version remains unknown. No database image or existing cluster is changed.
- [ ] **Switch to `ee-minimal-rhel9`.** `ee-supported-rhel9` is ~2.5GB; a minimal EE with only
      `redhat.openshift` and `kubernetes.core` baked in via `dependencies.galaxy` would be ~500MB.
      Blocked on getting gateway-compatible galaxy credentials working so collections can be
      pulled from PAH. Both `execution-environment/requirements.yml` and `sync-collections.yml` are kept
      ready for this; the EE definition already has the change staged as comments.
- [ ] **Route-host derivation is silent on failure.** A cluster that does not match the
      demo.redhat.com URL convention yields a wrong hostname and an unreachable deployment rather
      than an error. Consider asserting that `ocp_api_url` matches
      `^https://api\.[^:]+:6443$`, and pointing at `orchestrator_route_host` in the failure message.
- [ ] **`cnpg_storage_size` is not exposed as a survey field** — 10Gi is fixed at deploy time and
      resizing later means a PVC expansion.
