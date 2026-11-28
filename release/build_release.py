"""Build the two reproducible OfficeFlow ZIP layouts and their checksums."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "officeflow"
VERSION = "1.0.0"
LEGACY_SHA256 = "3757271276213d570581581d193156afee8b083899916a3b8901d25becaf75b4"
SKILL = "skills/office-workflow/"
COMMON = (
    "README.md", "README.zh-CN.md", "INSTALL.md", "FAQ.md", "LICENSE", "NOTICE",
    "CHANGELOG.md", "PRIVACY.md", "SECURITY.md", "assets/officeflow.svg",
    *(SKILL + filename for filename in (
        "SKILL.md", "agents/openai.yaml", "references/officecli.md",
        "references/native-export.md", "references/windows-pdf.md",
        "scripts/Initialize-OfficeFlow.ps1", "scripts/officeflow_environment.py",
        "scripts/officeflow_office.py", "scripts/officeflow_com.js",
        "scripts/officeflow_output.py", "scripts/officeflow_pdf.py",
        "scripts/requirements.txt", "scripts/requirements-ocr.txt",
    )),
)
TESTS = ("tests/README.md", "tests/test_workflows.py", "tests/test_codex_discovery.py")
MATERIALS = ("RELEASE_NOTES.md", "RELEASE_CHECKLIST.md", "SUBMISSION.md",
             "MARKETPLACE_EN.md", "REVIEW_TESTS.md", "LICENSE_AUDIT.md")


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def json_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def https_url(value):
    url = urlsplit(value)
    if url.scheme != "https" or not url.hostname or url.username or url.password or len(value) > 1024:
        raise argparse.ArgumentTypeError("Use a public HTTPS URL without embedded credentials.")
    return value


def manifests(args):
    portable = load(PLUGIN / "plugin.json")
    compatibility = load(PLUGIN / ".codex-plugin" / "plugin.json")
    for manifest in (portable, compatibility):
        if manifest["name"] != "officeflow" or manifest["version"] != VERSION:
            raise ValueError("Unexpected plugin identity/version.")
        if args.publisher_name:
            manifest["author"]["name"] = args.publisher_name
    extension = portable["extensions"]["com.openai"]
    if extension["requires_local_executor"] is not True or compatibility["requires_local_executor"] is not True:
        raise ValueError("Both formats must require a local executor.")
    if extension["interface"] != compatibility["interface"]:
        raise ValueError("The portable and compatibility listing metadata differ.")
    for interface in (extension["interface"], compatibility["interface"]):
        if args.publisher_name:
            interface["developerName"] = args.publisher_name
        for field, value in (
            ("websiteURL", args.website_url), ("supportURL", args.support_url),
            ("privacyPolicyURL", args.privacy_url), ("termsOfServiceURL", args.terms_url),
        ):
            if value:
                interface[field] = value
        if len(interface["shortDescription"]) > 30 or len(interface["developerName"]) > 80:
            raise ValueError("A display field exceeds the documented limit.")
        prompts = interface["defaultPrompt"]
        if not 1 <= len(set(prompts)) == len(prompts) <= 3 or any(len(prompt) > 128 for prompt in prompts):
            raise ValueError("Expected one to three distinct starter prompts of at most 128 characters.")
        for key in ("logo", "composerIcon"):
            location = interface[key]
            if not location.startswith("./") or location[2:] not in COMMON:
                raise ValueError(f"Unpackaged asset: {location}")
            image = ET.parse(PLUGIN / location[2:]).getroot()
            width, height = int(image.attrib["width"]), int(image.attrib["height"])
            if width != height or width < 48 or (PLUGIN / location[2:]).stat().st_size > 5 * 1024**2:
                raise ValueError(f"Invalid square SVG icon: {location}")
    if args.schema:
        from jsonschema import Draft202012Validator

        Draft202012Validator(load(args.schema)).validate(portable)
    return portable, compatibility


def pack(path, files):
    with ZipFile(path, "w") as archive:
        for name, payload in sorted(files.items()):
            member = ZipInfo(name)
            member.compress_type = ZIP_DEFLATED
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            archive.writestr(member, payload, compresslevel=9)
    with ZipFile(path) as archive:
        if archive.testzip() is not None or sorted(archive.namelist()) != sorted(files):
            raise ValueError(f"Archive verification failed: {path}")
        for name, expected in files.items():
            if archive.read(name) != expected:
                raise ValueError(f"Archive byte mismatch: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", type=Path, help="Optional local copy of the official Agent Plugins JSON schema.")
    parser.add_argument("--publisher-name", help="Publisher name confirmed against the Portal developer identity.")
    parser.add_argument("--website-url", type=https_url)
    parser.add_argument("--support-url", type=https_url)
    parser.add_argument("--privacy-url", type=https_url)
    parser.add_argument("--terms-url", type=https_url)
    parser.add_argument("--require-public-metadata", action="store_true")
    args = parser.parse_args()
    if args.require_public_metadata and not (args.publisher_name and args.support_url and args.privacy_url):
        parser.error("Supply the verified publisher name, public support URL and public privacy URL.")

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    legacy = dist / "OfficeFlow-0.1.0.zip"
    if legacy.exists() and sha256(legacy) != LEGACY_SHA256:
        raise ValueError("The archived 0.1.0 ZIP differs from its original checksum.")
    portable, compatibility = manifests(args)
    payload = {name: (PLUGIN / name).read_bytes() for name in COMMON}
    payload["plugin.json"] = json_bytes(portable)
    if not re.match(rb"---\s+name: office-workflow\s+description: .+\s+---",
                    payload[SKILL + "SKILL.md"]):
        raise ValueError("Invalid OfficeFlow skill frontmatter.")

    distribution = {f"plugins/officeflow/{name}": data for name, data in payload.items()}
    distribution.update({f"plugins/officeflow/{name}": (PLUGIN / name).read_bytes() for name in TESTS})
    distribution["plugins/officeflow/.codex-plugin/plugin.json"] = json_bytes(compatibility)
    marketplace = load(ROOT / "release" / "marketplace.json")
    for entry in marketplace["plugins"]:
        if entry["name"] != portable["name"] or entry["source"]["path"] != "./plugins/officeflow":
            raise ValueError("Marketplace source does not mirror the ZIP layout.")
    distribution[".agents/plugins/marketplace.json"] = json_bytes(marketplace)
    distribution["README.md"] = (
        "# OfficeFlow 1.0.0\n\n"
        "Start with [English installation instructions](plugins/officeflow/INSTALL.md) "
        "or the [Chinese readme](plugins/officeflow/README.zh-CN.md).\n"
    ).encode("utf-8")

    user_zip = dist / f"OfficeFlow-{VERSION}.zip"
    submission_zip = dist / f"OfficeFlow-{VERSION}-submission.zip"
    pack(user_zip, distribution)
    pack(submission_zip, payload)
    for filename in MATERIALS:
        (dist / filename).write_bytes((ROOT / "release" / filename).read_bytes())
    (dist / "SHA256SUMS.txt").write_text(
        "".join(f"{sha256(path)}  {path.name}\n" for path in (user_zip, submission_zip)),
        encoding="ascii", newline="\n",
    )
    print(f"Verified {len(distribution)} user entries and {len(payload)} submission entries.")


if __name__ == "__main__":
    main()

