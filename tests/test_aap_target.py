"""Exercise AAP target and credential wiring against local HTTPS doubles.

Test-only server rationale and verification: README.md#validation.
"""

import base64
import json
import os
from pathlib import Path
import shutil
import ssl
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import yaml


ROOT = Path(__file__).resolve().parents[1]


class AAPTargetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workspace = tempfile.TemporaryDirectory(prefix="orchestrator-target-test-")
        cls.directory = Path(cls.workspace.name)
        cls.cert = cls.directory / "gateway.pem"
        subprocess.run(
            [
                "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                "-keyout", str(cls.directory / "gateway.key"), "-out", str(cls.cert),
                "-days", "1", "-subj", "/CN=localhost",
                "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1",
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        cls.runner = shutil.which("ansible-playbook")
        if not cls.runner:
            raise unittest.SkipTest("ansible-playbook must already be installed")

    @classmethod
    def tearDownClass(cls):
        cls.workspace.cleanup()

    def setUp(self):
        self.requests = []
        self.matches = [{"id": 42, "name": "Syntara"}]
        self.fail_delete = False
        self.controller_environment = {}
        self.credentials = []
        self.credential_payloads = []
        self.sso_payloads = []
        test = self

        class Gateway(BaseHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def handle_request(self):
                path = urlsplit(self.path)
                # Consume the request before replying. Core 2.20 can stream the
                # body after headers; an early close otherwise causes EPIPE.
                body_bytes = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                test.requests.append((self.command, self.path, self.headers.get("Authorization")))
                status, body = 200, {}
                expected_auth = "Bearer temporary-test-token"
                if path.path.startswith("/api/v1/"):
                    expected_auth = "Bearer orchestrator-test-token"
                    if self.command == "GET" and path.path == "/api/v1/credentials":
                        body = {"resources": [dict(credential, inputs={
                            key: "$encrypted$" for key in credential["inputs"]
                        }) for credential in test.credentials]}
                    elif self.command == "POST" and path.path == "/api/v1/credentials":
                        payload = json.loads(body_bytes)
                        test.credential_payloads.append(payload)
                        test.credentials.append(dict(payload, id="execution-credential-id"))
                        # Echo secret inputs to prove registered responses stay masked.
                        status, body = 201, test.credentials[-1]
                    elif self.command == "POST" and path.path == "/api/v1/identity_providers/setup_aap_oidc":
                        test.sso_payloads.append(json.loads(body_bytes))
                        status, body = 201, {"id": "test-idp"}
                    else:
                        status = 404
                elif self.command == "POST" and path.path == "/api/gateway/v1/tokens/":
                    test.assertEqual(json.loads(body_bytes)["scope"], "write")
                    expected_auth = "Basic " + base64.b64encode(b"target-admin:target-password").decode()
                    status, body = 201, {"id": 99, "token": "temporary-test-token"}
                elif self.command == "GET" and path.path == "/api/gateway/v1/applications/":
                    test.assertEqual(parse_qs(path.query), {"name": ["Syntara"]})
                    body = {"count": len(test.matches), "results": test.matches}
                elif self.command == "DELETE" and path.path == "/api/gateway/v1/applications/42/":
                    status = 500 if test.fail_delete else 204
                elif self.command == "DELETE" and path.path == "/api/gateway/v1/tokens/99/":
                    status = 204
                else:
                    status = 404
                if self.headers.get("Authorization") != expected_auth:
                    status = 401
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                if status != 204:
                    self.wfile.write(json.dumps(body).encode())

            do_POST = handle_request
            do_GET = handle_request
            do_DELETE = handle_request

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(str(self.cert), str(self.directory / "gateway.key"))
        self.server.socket = context.wrap_socket(self.server.socket, server_side=True)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.variables = {
            "aap_gateway_url": f"https://localhost:{self.server.server_port}/",
            "aap_admin_username": "target-admin",
            "aap_admin_password": "target-password",
            "aap_cleanup_application_names": ["Syntara"],
            "aap_ca_path": str(self.cert),
            "orchestrator_aap_execution_username": "limited-execution-user",
            "orchestrator_aap_execution_password": "execution-password-canary",
        }

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def run_cleanup(self, playbook="cleanup-aap-orchestrator.yml", verbose=False):
        variables_file = self.directory / "launch.json"
        variables_file.write_text(json.dumps(self.variables))
        variables_file.chmod(0o600)
        environment = dict(os.environ)
        # Never inherit real attached credentials into this local-only fixture.
        for name in ("CONTROLLER_HOST", "CONTROLLER_USERNAME", "CONTROLLER_PASSWORD"):
            environment.pop(name, None)
        environment.update(self.controller_environment)
        environment.update(
            ANSIBLE_LOCAL_TEMP=str(self.directory / "local"),
            ANSIBLE_REMOTE_TEMP=str(self.directory / "remote"),
            ANSIBLE_NOCOLOR="1",
        )
        result = subprocess.run(
            [self.runner, "-i", "localhost,", str(playbook), "-e", f"@{variables_file}"]
            + (["-v"] if verbose else []),
            cwd=ROOT, env=environment, capture_output=True, text=True, timeout=60,
        )
        self.assertNotIn("target-password", result.stdout + result.stderr)
        self.assertNotIn("temporary-test-token", result.stdout + result.stderr)
        self.assertNotIn("execution-password-canary", result.stdout + result.stderr)
        self.assertNotIn("orchestrator-test-token", result.stdout + result.stderr)
        return result

    def assert_token_revoked(self):
        self.assertEqual(self.requests[-1][:2], ("DELETE", "/api/gateway/v1/tokens/99/"))

    def test_explicit_target_uses_gateway_token_and_exact_application(self):
        result = self.run_cleanup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.requests), 4)
        self.assertEqual(self.requests[2][:2], ("DELETE", "/api/gateway/v1/applications/42/"))
        self.assert_token_revoked()

    def test_demo_cleanup_accepts_self_signed_aap_without_a_ca_file(self):
        self.variables.pop("aap_ca_path")
        result = self.run_cleanup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.requests[2][:2], ("DELETE", "/api/gateway/v1/applications/42/"))
        self.assert_token_revoked()

    def test_explicit_cleanup_verification_rejects_an_untrusted_aap(self):
        self.variables.pop("aap_ca_path")
        self.variables["orchestrator_validate_certs"] = True
        result = self.run_cleanup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.requests, [])

    def test_absent_application_is_safe_and_revokes_token(self):
        self.matches = []
        result = self.run_cleanup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.requests), 3)
        self.assert_token_revoked()

    def test_survey_json_list_selects_exact_application(self):
        self.variables["aap_cleanup_application_names"] = '["Syntara"]'
        result = self.run_cleanup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.requests[2][:2], ("DELETE", "/api/gateway/v1/applications/42/"))
        self.assert_token_revoked()

    def test_ambiguous_names_fail_before_any_application_deletion(self):
        self.matches.append({"id": 43, "name": "Syntara"})
        result = self.run_cleanup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.requests), 3)
        self.assert_token_revoked()

    def test_unexpected_name_fails_before_any_application_deletion(self):
        self.matches = [{"id": 42, "name": "Unrelated Orchestrator"}]
        result = self.run_cleanup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.requests), 3)
        self.assert_token_revoked()

    def test_deletion_failure_still_revokes_temporary_token(self):
        self.fail_delete = True
        result = self.run_cleanup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(len(self.requests), 4)
        self.assert_token_revoked()

    def test_missing_or_unsafe_inputs_fail_before_network_access(self):
        good = self.variables.copy()
        cases = [
            {key: value for key, value in good.items() if key != "aap_gateway_url"},
            {key: value for key, value in good.items() if key != "aap_admin_password"},
            dict(good, aap_gateway_url="http://localhost"),
            dict(good, aap_gateway_url="https://user:password@localhost"),
            dict(good, aap_gateway_url="https://localhost/api/gateway"),
            dict(good, aap_gateway_url="https://localhost:invalid"),
            dict(good, aap_cleanup_application_names=[]),
            dict(good, aap_cleanup_application_names="Syntara"),
        ]
        for variables in cases:
            with self.subTest(keys=sorted(variables), url=variables.get("aap_gateway_url")):
                self.variables = variables
                self.assertNotEqual(self.run_cleanup().returncode, 0)
                self.assertEqual(self.requests, [])

    def run_deploy_preflight(self, assertions):
        source = yaml.safe_load((ROOT / "deploy-automation-orchestrator.yml").read_text())[0]
        preflight = source["pre_tasks"]
        target_check = next(t for t in preflight if "ansible.builtin.include_tasks" in t)
        target_check["ansible.builtin.include_tasks"] = str(ROOT / "tasks/validate-aap-target.yml")
        playbook = self.directory / "deploy-preflight.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost", "connection": "local", "gather_facts": False,
            "vars_files": [str(ROOT / "vars/main.yml")],
            "pre_tasks": preflight,
            "tasks": [{"ansible.builtin.assert": {"that": assertions}}],
        }]))
        return self.run_cleanup(playbook)

    def test_standalone_deploy_accepts_empty_survey_target_inputs(self):
        self.variables.update(aap_gateway_url="", aap_admin_username="", aap_admin_password="")
        result = self.run_deploy_preflight(["orchestrator_aap_url is not defined"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.requests, [])

    def test_deploy_preflight_selects_launch_target_without_repository_vault(self):
        result = self.run_deploy_preflight(["orchestrator_aap_url == aap_gateway_url.rstrip('/')"])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.requests, [])

    def test_partial_deploy_target_fails_before_ocp_changes(self):
        self.variables.pop("aap_admin_username")
        result = self.run_deploy_preflight(["true"])
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.requests, [])

    def test_execution_credential_defaults_to_attached_native_credential(self):
        self.variables.pop("orchestrator_aap_execution_username")
        self.variables.pop("orchestrator_aap_execution_password")
        self.controller_environment = {
            "CONTROLLER_USERNAME": "limited-execution-user",
            "CONTROLLER_PASSWORD": "execution-password-canary",
            "CONTROLLER_HOST": self.variables["aap_gateway_url"],
        }
        result = self.run_deploy_preflight([
            "orchestrator_aap_execution_username == 'limited-execution-user'",
            "orchestrator_aap_execution_password != aap_admin_password",
        ])
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.requests, [])

    def test_missing_execution_credentials_never_fall_back_to_sso_admin(self):
        for field in ("orchestrator_aap_execution_username", "orchestrator_aap_execution_password"):
            with self.subTest(field=field):
                original = self.variables.pop(field)
                result = self.run_deploy_preflight(["true"])
                self.variables[field] = original
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("SSO administrator credentials are never used", result.stdout)
                self.assertEqual(self.requests, [])

    def test_native_credential_host_must_match_selected_target(self):
        self.controller_environment["CONTROLLER_HOST"] = "https://other.example.com"
        result = self.run_deploy_preflight(["true"])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("CONTROLLER_HOST", result.stdout)
        self.assertEqual(self.requests, [])

    def test_runtime_credential_is_separate_from_sso_and_reused_on_repeat(self):
        source = yaml.safe_load((ROOT / "deploy-automation-orchestrator.yml").read_text())[0]
        deployment = next(t for t in source["tasks"] if t["name"] == "Deploy Orchestrator on OCP")
        integration = next(t for t in deployment["block"] if t["name"] == "Configure AAP integration")
        selected_names = {
            "Set up AAP as OIDC identity provider", "List existing credentials",
            "Create AAP workflow execution credential", "Set credential ID",
        }
        selected = [task for task in integration["block"] if task["name"] in selected_names]
        self.assertEqual(len(selected), 4)
        self.variables.update(
            orchestrator_url=self.variables["aap_gateway_url"].rstrip("/"),
            orchestrator_aap_url=self.variables["aap_gateway_url"].rstrip("/"),
            orchestrator_ca_path=str(self.cert), orch_token="orchestrator-test-token",
            orch_default_project_id="test-project", orch_aap_cred_type_id="test-aap-type",
            existing_idps={"json": {"resources": []}},
        )
        playbook = self.directory / "execution-credential.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost", "connection": "local", "gather_facts": False,
            "vars_files": [str(ROOT / "vars/main.yml")],
            "tasks": [{"no_log": True, "module_defaults": integration["module_defaults"],
                       "block": selected + [{"ansible.builtin.assert": {"that": [
                "orch_aap_credential_id == 'execution-credential-id'",
            ]}}]}],
        }]))
        for _ in range(2):
            result = self.run_cleanup(playbook)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(len(self.credential_payloads), 1)
        self.assertEqual(self.credential_payloads[0]["name"], "AAP Workflow Execution")
        self.assertEqual(self.credential_payloads[0]["inputs"], {
            "username": "limited-execution-user", "password": "execution-password-canary",
        })
        self.assertEqual(self.sso_payloads[0]["admin_username"], "target-admin")
        self.assertEqual(self.sso_payloads[0]["admin_password"], "target-password")
        self.assertIs(self.sso_payloads[0]["insecure_skip_tls_verify"], True)

        # A protected create remains protected even during verbose debugging.
        self.credentials.clear()
        self.variables.update(secure_logging=False, existing_idps={"json": {"resources": [{"name": "AAP"}]}})
        result = self.run_cleanup(playbook, verbose=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_existing_integrations_cannot_silently_reuse_another_target(self):
        source = yaml.safe_load((ROOT / "deploy-automation-orchestrator.yml").read_text())[0]

        def tasks(items):
            for task in items:
                yield task
                for section in ("block", "rescue", "always"):
                    yield from tasks(task.get(section, []))

        checks = [task for task in tasks(source["tasks"])
                  if task.get("name", "").startswith("Reject an existing AAP")]
        self.assertEqual(len(checks), 2)
        target = self.variables["aap_gateway_url"].rstrip("/")
        self.variables.update(
            orchestrator_aap_url=target,
            existing_idps={"json": {"resources": [{"name": "AAP", "configuration": {
                "issuer_url": target + "/api/gateway/o/"}}]}},
            existing_integrations={"json": {"resources": [{"name": "AAP Demo", "configuration": {
                "base_url": target}}]}},
        )
        playbook = self.directory / "target-drift.yml"
        playbook.write_text(yaml.safe_dump([{
            "hosts": "localhost", "connection": "local", "gather_facts": False, "tasks": checks,
        }]))
        self.assertEqual(self.run_cleanup(playbook).returncode, 0)
        self.variables["existing_idps"]["json"]["resources"][0]["configuration"]["issuer_url"] = "https://other.example.com/o/"
        self.assertNotEqual(self.run_cleanup(playbook).returncode, 0)
        self.variables["existing_idps"]["json"]["resources"][0]["configuration"]["issuer_url"] = target + "/o/"
        self.variables["existing_integrations"]["json"]["resources"][0]["configuration"]["base_url"] = "https://other.example.com"
        self.assertNotEqual(self.run_cleanup(playbook).returncode, 0)
        self.assertEqual(self.requests, [])


if __name__ == "__main__":
    unittest.main()
