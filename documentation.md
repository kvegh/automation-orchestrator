# Automation Orchestrator — Documentation

Deploys Red Hat Ansible Automation Orchestrator on OpenShift via OLM, with CloudNativePG for
PostgreSQL and AAP wired in as an OIDC identity provider and an automation integration.

Current instructions describe the installer source; dated validation and API
receipts retain their historical scope. Source 0.3.0 installer/core application and
one repeat passed on 2026-12-11 CET; business workflows and browser SSO remain
unverified. The original design plan is in
[PLAN.md](PLAN.md) — it is a historical planning artifact and several of its decisions were
superseded during implementation. This file is the current truth.

---

## Continuation and recreation

This repository owns reusable installer/cleanup playbooks, defaults and tests.
The private `automation-orchestrator-secrets` companion owns AAP CoP filetrees,
protected launch profiles and encrypted credentials. Start with both READMEs and
their decision histories. The required recovery baseline excludes historical
chat restoration, the old Beads database and a shared Dolt service; actual
repository-only recreation remains untested. Existing local tracker data stays
intact; repository documentation does not transfer operational authority.

The current source version is 0.3.0; private CaC is 0.7.0. Published acceptance
records are public `4444b70ce6dcc9738c275e6587aa5313d2ba4a57` and private
`8b1ddf72eafa1ac5189735da66edd35b477a2e71`. The actual installer ran public
`1bf0b6a0c266ebaf916ad7db6683cf8b0476c84a`. These are source/receipt checkpoints,
not release tags or proof that a presently reachable installation is unchanged.

### Prerequisites and ownership

1. Obtain the two repositories through established repository credentials. Use the
   existing approved external Vault source for the private `cac` Vault. Decryption
   material remains outside Git; do not select a replacement credential source.
2. Prepare a receiving AAP with the existing Core 2.20 runtime, Kubernetes client,
   jsonpatch and certified Hub access. Pinned collection requirements alone do not
   supply Python clients. The tested runtime was Core 2.20.10/Python 3.12.15.
3. Apply the private companion through the existing AutoDeploy use-case deployer:
   configuration before content; synchronize the required Hub collections before
   the project discovers playbooks. Import only creates AAP definitions. There is
   no Orchestrator cluster-provisioning stage in its current catalog entry.
4. A separately authorized disposable OpenShift cluster, working API/OAuth
   endpoints, storage, OLM catalogs and protected cluster-administrator inputs are
   needed for installation. The deploying AAP runtime must reach those endpoints;
   Orchestrator pods must reach the selected AAP HTTPS origin. Route ingress must
   also be reachable by its intended browser/API clients.
5. For integration, supply the selected AAP's administrator launch inputs for SSO
   bootstrap and attach the separate limited native AAP execution credential.
   Never substitute administrator access for missing workflow grants. Use the
   explicit target checks and the project-specific demo TLS choice documented
   below. Cleanup remains a separately authorized exact-name operation.

Cross-repository evidence: AutoDeploy's inspected
[content playbook at 880cbfe](https://github.com/kvegh/aap-autodeploy-configascode/blob/880cbfe144845e6670ad5837a098904d8ff6ed85/playbooks/usecase-aap-content.yml)
describes the shared configuration/content boundary and states that content
application launches no Orchestrator job template or workflow. The private companion records
the matching catalog and credential bindings. Generic VM provisioning belongs to
AutoDeploy; this installer receives a cluster and does not create one.

### Compatibility and verification limits

The existing successful run and repeat cover one selected disposable installation,
not arbitrary future contents of the `stable`/`stable-v1` catalogs. Manual
subscriptions are retained, but the deployment approves their current InstallPlan;
a rerun can therefore adopt a newly offered operator. Exact installed operator
and PostgreSQL versions were not retained in the available acceptance receipt.
Do not infer a version freeze or fully reproducible binary selection.

The [current official 2026.8 requirements](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/install-automation_orchestrator_system_requirements),
read on 2026-12-11, now describe an execution-plane database and Secret alongside
the application/Temporal databases. This source retains its three-database CR
shape and `max_connections: 200`. This is a source/documentation compatibility
gap to reconcile with the actual selected operator before a new recreation; it
is not evidence that the earlier tested installation failed. No new database,
image pin, schema migration or production topology is selected by this note.
CloudNativePG still selects the image under the approved demo decision.

Run the local regressions and deployed verifier described in README only within
their stated scope. The deployed verifier creates a login session and reads the
administrator identity and credential types. It does not create a business
workflow, launch an AAP job, exercise human SSO or prove builder authorization.
The single approved repeat also compared resource/Secret/integration identity
and preservation independently; the verifier alone does not automate that full
comparison. New live runs require current target authority and protected inputs.
Fresh-agent repository-only recreation has not been tested.

### Deferred workflow contract and next safe step

The three approved workflow sequences, dependency boundaries and unselected
inputs are preserved in [TODO.md](TODO.md). The user deferred their implementation
and deployment on 2026-12-09; do not resume them from historical approval evidence.
The [official workflow API](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/develop-manage_workflows_through_the_api)
supports creation, so the earlier unknown-create-endpoint assumption is obsolete.
The native OLM approach remains selected; no `aapctl` installation is required.

SSO authentication does not establish AAP authorization. As the
[official integration documentation](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/configure-integrations_in_the_automation_orchestrator)
explains, integration credentials serve discovery/health; runtime credentials
are separately configured in the workflow builder. Which AAP identity filters
builder choices, node-credential precedence, exact template grants and actual
runtime execution remain to be verified. Do not grant Organization Execute to
work around discovery limitations.

The next safe step is repository/source compatibility review for the selected
operator and current protected-input availability, without cluster calls. If the
owner resumes workflow delivery, resolve the AI service/model and protected
endpoint/credential references, enumerate the exact templates, then obtain the
required architecture/target decisions before implementing or launching them.
ServiceNow selection, operator-selected PostgreSQL, separate cleanup and the
limited-account policy are already resolved; do not ask those choices again.

## Supported versions

From the official [Red Hat 2026.8 requirements](https://docs.redhat.com/en/documentation/automation_orchestrator/2026.8/install-automation_orchestrator_system_requirements); these are product requirements, not a fully tested compatibility matrix:

| Component | Supported version |
|---|---|
| OpenShift Container Platform | 4.14 or later (x86_64 and ARM64) |
| Ansible Automation Platform | 2.7 or later, reachable on port 443 |
| PostgreSQL | 15 |

No elevated cluster permissions are required beyond what OLM operator installation needs.

**CloudNativePG is not supported by Red Hat.** The install guide describes it as provided "for
convenience and prototyping" and directs support questions to the upstream CloudNativePG
partners. It is used here because this is a demo deployment. The product production topology requires its own
PostgreSQL 15 service. This demo playbook always creates CNPG; adapting it for an
external production database is outside the approved installer design.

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

The installer running on AAP connects to OpenShift API/OAuth endpoints and the
Orchestrator route. The running Orchestrator connects to the selected AAP gateway
over HTTPS/443. Cluster, AAP and browser routes therefore need the corresponding
network reachability; a successful definition import proves none of these paths.

---

## Prerequisites

- OpenShift 4.14+ with the `redhat-operators` and `certified-operators` CatalogSources present
  (required by the selected subscriptions; the lean installer no longer performs
  the old redundant catalog preflight).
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
| `orchestrator_validate_certs` | Defaults to `false` for the owner-selected demo. Set `true` explicitly to verify certificates for deployment, cleanup and functional checks. |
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

The native authentication module discovers OAuth from the cluster API. Route
hostname derivation configures the Orchestrator ingress only.

### Non-secret defaults (`vars/main.yml`)

`orchestrator_namespace`, `cnpg_namespace`, `orchestrator_channel`, `cnpg_channel`,
`orchestrator_operator_name`, `cnpg_operator_name`, `orchestrator_cr_name`, `cnpg_cluster_name`,
`cnpg_instances`, `cnpg_storage_size`, `pg_port`, `pg_ssl_mode`.

`orchestrator_validate_certs` defaults to `false` for this demo project. All
HTTP clients retain HTTPS and skip certificate verification by default. The same
setting drives Orchestrator identity-provider and AAP integration creation, with
`insecure_skip_tls_verify` set to its inverse. No additional TLS survey answer or
CA bootstrap is required. This explicit owner-approved exception supersedes the
earlier mandatory-verification choice within WF7 only.

Set `orchestrator_validate_certs: true` for verified connections. In that mode,
`ocp_ca_bundle` can contain the trusted API/OAuth PEM bundle, staged in an owned
temporary file and removed on success or failure. `orchestrator_ca_path` can name
an existing Orchestrator-route CA file; `aap_ca_path` serves cleanup requests.
These are optional when the endpoints are already in normal system trust.
The default demo path does not prepare a CA file even if an old bundle is retained
in protected launch inputs. Legacy endpoint-specific flags and the retired
`disable_tls_verification` survey are not used; the single project variable controls
the behavior consistently.

Authentication tasks and the deployment block always protect credential bodies,
generated passwords, token facts and authenticated responses. The summary contains
no generated administrator password. The unused secure_logging survey switch is
removed; legacy values cannot disable these protections. Any necessary protected
debugging requires a deliberate source change followed by restoration.

---

## What the playbook does

`deploy-automation-orchestrator.yml`, single play against `localhost`, in this order:

1. Validate launch inputs and derive the requested ingress hostname.
2. Prepare any trusted CA bundle and authenticate with certified OpenShift auth.
3. Reuse one OLM sequence for CloudNativePG and Orchestrator: create namespaces,
   groups and Manual subscriptions, approve each current InstallPlan and wait.
4. Read/reuse the three existing password Secrets; generate/create only missing ones.
5. Create CloudNativePG with the existing databases and operator-selected image;
   wait for Ready through the Kubernetes module.
6. Create the Orchestrator custom resource and wait for Ready.
7. Print the route and database host, with no administrator password.
8. Optionally configure SSO and the separate AAP execution credential/integration.
9. Remove any temporary CA file on success or failure.

### Why the admin email gets changed

The Orchestrator CR creates a local `admin` user with email `admin@example.com`. If the AAP admin
has the same email, OIDC login fails with *"This email is already associated with an existing
account"* and SSO is dead. The playbook PATCHes the local admin to
`local-admin@orchestrator.internal` before setting up the identity provider.

Changing the email can invalidate the JWT. Email update and immediate
re-authentication share the same explicit condition: run both when the stored
email differs; skip both when it is already correct. Do not rely on URI PATCH
changed status to decide whether authentication must be refreshed.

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

### 2026-12-11 — current installer and one repeat

Source 0.3.0 completed installer/core authenticated application acceptance and one
same-target/source/input repeat; the full scoped receipt is in
[design history](design_decisions_history.md#complete-installer-and-core-functional-acceptance--recorded-2026-12-11-005143-cet).
The first run took 256.341 seconds; the repeat took 36.182 seconds with zero changed
or failed tasks. Resource identities, three Secret identities/values and exactly
one integration, execution credential and identity provider were preserved.
Browser SSO, AAP business-job execution and all three deferred workflows remain
unverified. This supersedes older pending-installer wording for that selected
installation only; no new run occurred during this documentation review.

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
- **Operators** — resources are reused; a new catalog InstallPlan can still change
  the selected software on a later repeat. Exact versions are not pinned.
- **Orchestrator objects** — identity provider, credential and integration are each preceded by a
  list call and skipped if a match already exists.
- **Admin email PATCH and re-authentication** — both run only when the stored
  email needs correction (see above).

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
| `vars/main.yml` | Non-secret defaults |
| `vars/vault.yml` | Legacy encrypted inputs; not loaded by either deployment or cleanup |
| `vars/vault.yml.example` | Optional launch-input template — copy outside the checkout and encrypt |
| `tasks/validate-aap-target.yml` | Shared explicit-target input validation |
| `tests/test_aap_target.py` | Local HTTPS behavior tests |
| `design_decisions_history.md` | Decision rationale and implementation commit references |
| `collections/requirements.yml` | Pinned native AAP project dependencies from the receiving Hub |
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

The unused local EE definition, duplicate collection requirements and standalone
Hub-sync playbook have been removed. Normal project sync and the receiving AAP's
supplied EE are the single runtime path. The historical encrypted runtime Vault
is retained without loading it. Historical plans record the older setup.

## Running it

### As an AAP job template (the intended path)

1. **Project** — point at this repo, enable `scm_update_on_launch` so the playbook is always current.
2. **Execution environment** — the receiving AAP's approved Core 2.20 environment
   with the Kubernetes Python client and jsonpatch; this project does not build an image.
3. **Inventory** — one `localhost` host with `ansible_connection: local`. The play also sets
   `connection: local`, so any inventory works.
4. **Job template** — project + EE + inventory + `deploy-automation-orchestrator.yml`.
5. **Survey or credential injection** — `ocp_api_url` (text) and `ocp_admin_password` (password).
   Add `ocp_admin_username` if needed. For AAP integration, supply `aap_gateway_url`,
   `aap_admin_username`, and `aap_admin_password` together. The last is a password field.
6. **Execution credential** — for integration, attach the limited native AAP
   credential described in README; the SSO administrator is never its fallback.
7. **Vault credential** — needed only if an explicitly loaded launch variables file is encrypted.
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

## Current implementation decisions

- Use native Ansible with certified OpenShift authentication/resource modules
  and pinned Kubernetes queries; no `oc`, shell or custom runtime helpers.
- Install through OLM on a disposable external cluster, using the existing
  Manual subscription/deployment-time approval behavior.
- Let CloudNativePG select its PostgreSQL image. Retain the single-instance demo
  topology and its existing database bootstrap.
- Use the receiving AAP's supplied Core 2.20 EE and normal project requirements.
- Keep SSO administrator inputs separate from limited workflow-execution inputs.
  The private companion owns the account and protected credential material.
- Use the owner-selected demo TLS default while preserving HTTPS, explicit target checks and exact cleanup.
- Keep cleanup as a separate job; demo workflow deployment remains deferred.

---

## Orchestrator REST API reference (historical contract)

The examples below record the older verified backend contract. Current official
2026.8 API documentation also exists; confirm the target schema before extending
these payloads or claiming current backend acceptance. The API is Pydantic v2 with `extra="forbid"`, so any unknown field is rejected outright.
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

The deployment sets `insecure_skip_tls_verify` to the inverse of
`orchestrator_validate_certs`: true for the default demo, false for explicit
verified mode. For verified integration with a private CA, configure the correct
trust in the pods before integration.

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
`api_key: "{{ orchestrator_ocp_auth.openshift_auth.api_key }}"` raises an undefined-variable error. Wrap the k8s tasks in a
`block:` and put `module_defaults` on the block.

**Certified authentication handles discovery and CSRF.** The pinned 6.0.0
module sends the challenging-client CSRF header and honors TLS verification.
A supplied `ocp_ca_bundle` must trust both API discovery and the OAuth route;
otherwise system trust is used. It is not necessary to hand-code the OAuth URL
or parse a token from a redirect.

**`no_log` is mandatory on credential-bearing tasks.** AAP job events record
`invocation.module_args.body` verbatim, including plaintext passwords. The affected tasks are the
certified OCP authentication, Orchestrator login and re-login, `setup_aap_oidc`, and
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
- [ ] **Route-host derivation is silent on failure.** A cluster that does not match the
      demo.redhat.com URL convention yields a wrong hostname and an unreachable deployment rather
      than an error. Consider asserting that `ocp_api_url` matches
      `^https://api\.[^:]+:6443$`, and pointing at `orchestrator_route_host` in the failure message.
- [ ] **`cnpg_storage_size` is not exposed as a survey field** — 10Gi is fixed at deploy time and
      resizing later means a PVC expansion.
