"""Report Windows capabilities for OfficeFlow without installing dependencies."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import importlib
from importlib import metadata
from inspect import signature
import json
import os
import re
import shutil
import sys
from pathlib import Path


def registered(prog_id):
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, f"{prog_id}\\CLSID") as key:
            clsid = winreg.QueryValueEx(key, None)[0]
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, f"CLSID\\{clsid}\\LocalServer32"):
            return True
    except FileNotFoundError:
        return False


def module_status(name, distribution):
    try:
        module = importlib.import_module(name)
        if name == "pypdf":
            if "remove_duplicates" not in signature(module.PdfWriter.compress_identical_objects).parameters:
                raise ImportError("Upgrade pypdf for OfficeFlow lossless deduplication.")
        if name == "pymupdf" and not callable(getattr(module.Pixmap, "pdfocr_tobytes", None)):
            raise ImportError("PyMuPDF has no integrated PDF OCR.")
        return {"available": True, "version": metadata.version(distribution)}
    except (ImportError, OSError, AttributeError) as error:
        return {"available": False, "error": str(error)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", default="eng+chi_sim")
    parser.add_argument("--tessdata", type=Path)
    args = parser.parse_args()
    codes = args.language.split("+")
    if any(not re.fullmatch(r"[A-Za-z0-9_-]+", code) for code in codes):
        parser.error("Use Tesseract language codes joined by '+'.")
    if os.name != "nt":
        parser.exit(1, "OfficeFlow requires a local Windows executor.\n")
    configured = os.environ.get("TESSDATA_PREFIX")
    data = args.tessdata or (Path(configured) if configured else None)
    com_apps = ("Word", "Excel", "PowerPoint")
    host = Path(os.environ["SystemRoot"]) / "System32" / "cscript.exe"
    status = {
        "platform": sys.platform,
        "python": {"executable": sys.executable, "version": sys.version.split()[0],
                   "supported": sys.version_info >= (3, 11) and sys.maxsize > 2**32},
        "officecli": shutil.which("officecli"),
        "windows_script_host": str(host) if host.is_file() else None,
        "office_com_registered": {app: registered(app + ".Application") for app in com_apps},
        "python_packages": {name: module_status(name, dist) for name, dist in (
                            ("pypdf", "pypdf"), ("pypdfium2", "pypdfium2"),
                            ("PIL", "Pillow"), ("reportlab", "reportlab"), ("pymupdf", "PyMuPDF"))},
        "tessdata": str(data.resolve()) if data else None,
        "ocr_language_files": {code: bool(data and (data / f"{code}.traineddata").is_file()) for code in codes},
    }
    print(json.dumps(status, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()

