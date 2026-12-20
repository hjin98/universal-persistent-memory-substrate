"""Set up the isolated host shared by one test launcher and its children."""

import atexit
import os
from pathlib import Path
import shutil
import sys
import tempfile

from .gateb_site import sitecustomize

SITE_SOURCE = Path(sitecustomize.__file__)


def make_site(directory):
    directory = Path(directory).resolve()
    root = directory / "host"
    for name in ("run", "etc", "mnt/upms", "proc", "sys", "dev", "home"):
        (root / name).mkdir(parents=True, exist_ok=True)
    site = directory / "site"
    site.mkdir()
    shutil.copyfile(SITE_SOURCE, site / "sitecustomize.py")
    return root, site


def bind(directory):
    if root := getattr(sys, "_upms_fixture_bound", None):
        return root
    root, site = make_site(directory)
    site = site.absolute()
    os.environ["UPMS_FIXTURE_SITE"] = str(site)
    inherited = os.environ.get("PYTHONPATH")
    entries = [] if inherited is None else [os.path.abspath(path) for path in inherited.split(os.pathsep)]
    os.environ["PYTHONPATH"] = os.pathsep.join((str(site), *entries))
    sitecustomize.install(root)
    return root.absolute()


def ensure_bound():
    if root := getattr(sys, "_upms_fixture_bound", None):
        return root
    directory = tempfile.TemporaryDirectory(prefix="upms-host-")
    atexit.register(directory.cleanup)
    return bind(directory.name)


def isolated_entry(source, module):
    """The -I fixture children need an explicit entry to the same test-only binding."""
    site = Path(os.environ["UPMS_FIXTURE_SITE"]) / "sitecustomize.py"
    return ("import runpy, sys; "
            f"sys.path.insert(0, {str(source)!r}); runpy.run_path({str(site)!r}); "
            f"from upms.{module} import main; raise SystemExit(main(sys.argv[1:]))")
