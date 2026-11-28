"""Stage complete outputs before publishing them on Windows."""
# SPDX-License-Identifier: Apache-2.0

import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


def local_path(path):
    absolute = os.path.abspath(path)
    if os.name == "nt" and not absolute.startswith("\\\\?\\") and len(absolute.encode("utf-16-le")) >= 440:
        if absolute.startswith("\\\\"):
            absolute = "\\\\?\\UNC\\" + absolute[2:]
        else:
            absolute = "\\\\?\\" + absolute
    return Path(absolute)


def output_path(path, suffix=None):
    destination = local_path(path)
    if os.path.lexists(destination):
        raise FileExistsError(f"Output already exists: {destination}")
    if suffix and destination.suffix.lower() != suffix:
        raise ValueError(f"Output filename must end in {suffix}: {destination}")
    if not destination.parent.is_dir():
        raise FileNotFoundError(f"Output parent directory is missing: {destination.parent}")
    return destination


@contextmanager
def new_output(path, *, suffix=None, directory=False):
    if os.name != "nt":
        raise RuntimeError("OfficeFlow requires Windows for no-overwrite publishing.")
    destination = output_path(path, suffix)
    with TemporaryDirectory(prefix=".officeflow-", dir=destination.parent) as scratch:
        # Use a short staging filename even when the final basename is long.
        temporary = Path(scratch) / ("pages" if directory else "result")
        if directory:
            temporary.mkdir()
        yield temporary
        # Windows rename also refuses a destination created during processing.
        temporary.rename(destination)

