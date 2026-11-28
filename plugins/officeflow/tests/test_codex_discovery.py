"""Install the final ZIP in a clean Codex profile and exercise the installed skill."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from reportlab.pdfgen.canvas import Canvas


MARKETPLACE = "officeflow-windows"
PLUGIN = f"officeflow@{MARKETPLACE}"
SKILL = "office-workflow"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run_cli(executable, environment, root, *arguments):
    result = subprocess.run(
        [executable, *arguments], cwd=root, env=environment,
        encoding="utf-8", errors="replace", capture_output=True, timeout=45, check=False,
    )
    check(result.returncode == 0, f"{arguments}: {result.stderr or result.stdout}")
    return result.stdout


def read_response(stream, request_id):
    for line in stream:
        message = json.loads(line)
        if message.get("id") == request_id:
            check("error" not in message, message.get("error"))
            return message["result"]
    raise RuntimeError(f"Codex closed the stream before responding to request {request_id}.")


def verify_app_server(executable, root, environment, installed, work):
    with (work / "app-server.log").open("wb") as log:
        with subprocess.Popen(
            [executable, "app-server", "--listen", "stdio://"], cwd=root, env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log,
            encoding="utf-8", errors="replace",
        ) as server, ThreadPoolExecutor(max_workers=1) as reader:
            def notify(message):
                server.stdin.write(json.dumps(message) + "\n")
                server.stdin.flush()

            def request(request_id, method, params):
                notify({"id": request_id, "method": method, "params": params})
                return reader.submit(read_response, server.stdout, request_id).result(timeout=35)

            try:
                request(1, "initialize", {
                    "clientInfo": {"name": "officeflow-smoke-test", "version": "1.0.0"},
                    "capabilities": {"experimentalApi": True},
                })
                notify({"method": "initialized"})
                details = request(2, "plugin/read", {
                    "marketplacePath": str(root / ".agents" / "plugins" / "marketplace.json"),
                    "pluginName": "officeflow",
                })
                check(SKILL in json.dumps(details), f"Codex plugin details omitted {SKILL}.")

                list_parameters = {"cwds": [str(root)], "forceReload": True}
                catalog = request(3, "skills/list", list_parameters)
                skills = [skill for entry in catalog["data"] for skill in entry["skills"]]
                expected = installed / "skills" / SKILL / "SKILL.md"
                conflicts = {"officecli", "office-to-pdf", "pdf", SKILL}
                request_id = 4
                for skill in skills:
                    skill_path = Path(skill["path"]).resolve()
                    if skill["name"].split(":")[-1] in conflicts and skill_path != expected:
                        request(request_id, "skills/config/write", {"path": str(skill_path), "enabled": False})
                        print(f"Disabled host-discovered {skill['name']} only in the test profile.", flush=True)
                        request_id += 1
                catalog = request(request_id, "skills/list", list_parameters)
                enabled = [skill for entry in catalog["data"] for skill in entry["skills"] if skill["enabled"]]
                known = {skill["name"].split(":")[-1] for skill in enabled}
                check(not known.intersection({"officecli", "office-to-pdf", "pdf"}),
                      f"The isolated test discovered a global skill: {known}")
                matches = [skill for skill in enabled if skill["name"].split(":")[-1] == SKILL]
                check(len(matches) == 1, f"Expected one {SKILL}, got {matches}; skills: {known}")
                skill_file = Path(matches[0]["path"]).resolve()
                check(skill_file == expected, f"Skill resolved to {skill_file}, expected {expected}.")

                probe = work / "Synthetic smoke test.pdf"
                fixture = Canvas(str(probe))
                fixture.drawString(72, 720, "OfficeFlow isolated Codex smoke test")
                fixture.save()
                execution = request(request_id + 1, "command/exec", {
                    "command": [sys.executable, str(skill_file.parent / "scripts" / "officeflow_pdf.py"),
                                "inspect", str(probe), "--text"],
                    "cwd": str(work),
                    "timeoutMs": 15000,
                    "sandboxPolicy": {"type": "externalSandbox", "networkAccess": "restricted"},
                })
                check(execution["exitCode"] == 0, execution)
                inspected = json.loads(execution["stdout"])
                check(inspected["page_count"] == 1, inspected)
                check("OfficeFlow isolated Codex smoke test" in inspected["pages"][0]["text"], inspected)
                print(f"Codex discovered {matches[0]['name']} in its isolated installation cache.", flush=True)
                print("Codex executed the installed PDF inspection on the synthetic fixture.", flush=True)
            finally:
                if server.poll() is None:
                    server.terminate()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="Final user distribution ZIP.")
    parser.add_argument("--work-dir", type=Path, default=Path(".officeflow-test"))
    parser.add_argument("--codex", default="codex", help="Codex executable or its path.")
    parser.add_argument("--tessdata", type=Path, help="Also run all workflow tests on the installed skill.")
    parser.add_argument("--chinese-font", type=Path)
    args = parser.parse_args()
    executable = shutil.which(args.codex)
    if not executable:
        parser.error(f"Codex executable not found: {args.codex}")
    base = args.work_dir.resolve()
    base.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="discovery-", dir=base))
    root = work / "OfficeFlow installed from ZIP"
    with zipfile.ZipFile(args.archive) as archive:
        check(archive.testzip() is None, "Distribution archive failed its CRC check.")
        archive.extractall(root)
    profile = work / "user"
    state = profile / ".codex"
    state.mkdir(parents=True)
    environment = os.environ.copy()
    environment["USERPROFILE"] = str(profile)
    environment["CODEX_HOME"] = str(state)
    environment["OFFICEFLOW_EXPORTER_DIR"] = str(work / "legacy exporter deliberately missing")
    environment.pop("PYTHONPATH", None)
    print(f"Isolated Codex profile: {state}", flush=True)

    run_cli(executable, environment, root, "plugin", "marketplace", "add", str(root))
    catalog = json.loads(run_cli(executable, environment, root, "plugin", "list",
                                 "--marketplace", MARKETPLACE, "--available", "--json"))
    check(any(entry["pluginId"] == PLUGIN for entry in catalog["available"]), catalog)
    installation = json.loads(run_cli(executable, environment, root, "plugin", "add", PLUGIN, "--json"))
    installed = Path(installation["installedPath"]).resolve()
    check(installed.is_relative_to(state), f"Unexpected plugin cache: {installed}")
    manifest = json.loads((installed / "plugin.json").read_text(encoding="utf-8"))
    check(manifest["version"] == "1.0.0", manifest)
    check(manifest["extensions"]["com.openai"]["requires_local_executor"], manifest)
    verify_app_server(executable, root, environment, installed, work)
    if args.tessdata:
        runtime = work / "Dependencies check-only"
        report = subprocess.run(
            ["powershell.exe", "-NoProfile", "-File",
             str(installed / "skills" / SKILL / "scripts" / "Initialize-OfficeFlow.ps1"),
             "-CheckOnly", "-Python", sys.executable, "-Tessdata", str(args.tessdata.resolve()),
             "-StateDirectory", str(runtime)],
            cwd=work, env=environment, timeout=45, capture_output=True, encoding="utf-8", check=True,
        )
        detection = json.loads(report.stdout)
        check(not detection["proposed_actions"], detection)
        check(not runtime.exists(), "Dependency check created a state directory.")
        print("Installed initializer reused the available dependencies in check-only mode.", flush=True)
        command = [sys.executable, str(installed / "tests" / "test_workflows.py"),
                   "--plugin-root", str(installed), "--tessdata", str(args.tessdata.resolve()),
                   "--work-dir", str(base)]
        if args.chinese_font:
            command += ["--chinese-font", str(args.chinese_font.resolve())]
        runtime_environment = environment.copy()
        # Office COM uses the real interactive Windows profile. Only Codex
        # discovery needs a synthetic USERPROFILE, and CODEX_HOME stays isolated.
        if "USERPROFILE" in os.environ:
            runtime_environment["USERPROFILE"] = os.environ["USERPROFILE"]
        else:
            runtime_environment.pop("USERPROFILE", None)
        subprocess.run(command, cwd=work, env=runtime_environment, timeout=240, check=True)

    run_cli(executable, environment, root, "plugin", "remove", PLUGIN)
    check(not installed.exists(), f"Codex retained the uninstalled plugin cache: {installed}")
    # Outside the extraction root, the marketplace cannot be rediscovered from its workspace path.
    run_cli(executable, environment, work, "plugin", "marketplace", "remove", MARKETPLACE)
    print("Removed OfficeFlow and its marketplace from the isolated profile.", flush=True)


if __name__ == "__main__":
    main()
