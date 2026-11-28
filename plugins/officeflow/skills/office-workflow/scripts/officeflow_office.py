"""Export DOCX, XLSX and PPTX with installed desktop Office."""
# SPDX-License-Identifier: Apache-2.0

import argparse
import ctypes
import os
import shutil
import subprocess
import sys
import zipfile
from contextlib import contextmanager
from ctypes import wintypes
from pathlib import Path
from tempfile import TemporaryDirectory

from officeflow_output import local_path, new_output, output_path


OFFICE_PARTS = {
    ".docx": "word/document.xml",
    ".xlsx": "xl/workbook.xml",
    ".pptx": "ppt/presentation.xml",
}
WORKER = Path(__file__).with_name("officeflow_com.js")


@contextmanager
def export_lock():
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.ReleaseMutex.argtypes = kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    lock = kernel.CreateMutexW(None, False, r"Local\OfficeFlow-1-NativeExport")
    if not lock:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        status = kernel.WaitForSingleObject(lock, 0)
        if status == 258:
            raise RuntimeError("Another OfficeFlow export is running in this Windows session.")
        if status not in (0, 128):  # WAIT_OBJECT_0, WAIT_ABANDONED
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            yield
        finally:
            kernel.ReleaseMutex(lock)
    finally:
        kernel.CloseHandle(lock)


def verify_office_package(path):
    if path.suffix.lower() not in OFFICE_PARTS:
        raise ValueError(f"Expected DOCX, XLSX or PPTX: {path}")
    if not path.is_file():
        raise FileNotFoundError(f"Office input not found: {path}")
    try:
        with zipfile.ZipFile(path) as package:
            if not {"[Content_Types].xml", OFFICE_PARTS[path.suffix.lower()]}.issubset(package.namelist()):
                raise ValueError(f"Office package does not match its filename: {path}")
    except zipfile.BadZipFile as error:
        raise ValueError(f"Damaged or encrypted Office package: {path}") from error


def stage_source(source, scratch):
    if len(str(source).encode("utf-16-le")) // 2 < 180:
        return source
    staged = scratch / f"source{source.suffix.lower()}"
    shutil.copyfile(source, staged)
    try:
        # Preserve Mark of the Web when Office must use a short path.
        zone = Path(f"{source}:Zone.Identifier").read_bytes()
    except FileNotFoundError:
        return staged
    Path(f"{staged}:Zone.Identifier").write_bytes(zone)
    return staged


def run_worker(executable, source, output, timeout):
    try:
        result = subprocess.run(
            [str(executable), "//B", "//Nologo", "//U", str(WORKER), str(source),
             str(output), source.suffix.lower()[1:]],
            capture_output=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            f"Office conversion timed out after {timeout:g}s. Save and close any "
            "Office window left waiting on a dialog before retrying."
        ) from error
    if result.returncode:
        raw = result.stderr or result.stdout
        encoding = "utf-16-le" if b"\0" in raw else "oem"
        detail = raw.decode(encoding, errors="replace").strip().lstrip("\ufeff")
        if "access is denied" in detail.lower() or "0x80070005" in detail.lower():
            detail += " Run in an authorized, signed-in Windows desktop context with Office access."
        raise RuntimeError(f"Native Office export failed. {detail or f'Worker exit code {result.returncode}.'}")


def convert(source, destination, executable, timeout):
    from pypdf import PdfReader

    with new_output(destination, suffix=".pdf") as publish, TemporaryDirectory(prefix="of-") as work:
        scratch = Path(work)
        target = scratch / "export.pdf"
        run_worker(executable, stage_source(source, scratch), target, timeout)
        if not target.is_file():
            raise ValueError("Office completed without writing a PDF.")
        with target.open("rb") as stream:
            pages = len(PdfReader(stream, strict=True).pages)
        if pages < 1:
            raise ValueError("Office returned a PDF with zero pages.")
        shutil.copyfile(target, publish)
    print(f"Exported {pages} page(s) to {destination}", flush=True)


def parse_jobs(args):
    sources = [local_path(source) for source in args.inputs]
    if len(sources) > 1 and not args.output_dir:
        raise ValueError("Batch export requires --output-dir.")
    if args.output:
        targets = [args.output]
    else:
        targets = [(args.output_dir or source.parent) / (source.stem + ".pdf") for source in sources]
    targets = [output_path(path, ".pdf") for path in targets]
    if len(set(targets)) != len(targets):
        raise ValueError("Batch has colliding PDF basenames. Choose distinct output filenames.")
    for source in sources:
        verify_office_package(source)
    return zip(sources, targets)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs="+")
    destinations = parser.add_mutually_exclusive_group()
    destinations.add_argument("--output", type=Path, help="New PDF filename for a single document.")
    destinations.add_argument("--output-dir", type=Path, help="Existing folder for new batch outputs.")
    parser.add_argument("--timeout", type=float, default=120, help="Maximum COM worker seconds per file.")
    args = parser.parse_args()
    if not 0 < args.timeout <= 3600:
        parser.error("--timeout must be greater than 0 and at most 3600 seconds.")
    try:
        if os.name != "nt":
            raise RuntimeError("Use OfficeFlow in a signed-in Windows desktop session.")
        executable = Path(os.environ["SystemRoot"]) / "System32" / "cscript.exe"
        if not executable.is_file():
            raise FileNotFoundError("Windows Script Host (cscript.exe) is required for native export.")
        jobs = parse_jobs(args)
        import pypdf  # Check before starting Office.
        with export_lock():
            for source, destination in jobs:
                print(f"Exporting {source}", flush=True)
                convert(source, destination, executable, args.timeout)
    except ModuleNotFoundError as error:
        parser.exit(1, f"OfficeFlow needs pypdf to verify exports. Install requirements.txt ({error}).\n")
    except Exception as error:
        parser.exit(1, f"export: {error}\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    main()

