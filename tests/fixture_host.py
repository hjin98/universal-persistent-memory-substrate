"""Set up the isolated host shared by one test launcher and its children."""

from pathlib import Path
import os
import shutil

from .gateb_site import sitecustomize

SITE_SOURCE = Path(sitecustomize.__file__)


def make_site(directory):
    directory = Path(directory)
    root = directory / "host"
    for name in ("run", "etc", "mnt/upms", "proc", "sys", "dev", "home"):
        (root / name).mkdir(parents=True, exist_ok=True)
    site = directory / "site"
    site.mkdir()
    shutil.copyfile(SITE_SOURCE, site / "sitecustomize.py")
    return root, site


def bind(directory):
    root, site = make_site(directory)
    os.environ["UPMS_FIXTURE_SITE"] = str(site)
    os.environ["PYTHONPATH"] = os.pathsep.join(filter(None, (str(site), os.environ.get("PYTHONPATH"))))
    sitecustomize.install(root)
    return root


def isolated_entry(source, module):
    """The -I fixture children need an explicit entry to the same test-only binding."""
    site = Path(os.environ["UPMS_FIXTURE_SITE"]) / "sitecustomize.py"
    return ("import runpy, sys; "
            f"sys.path.insert(0, {str(source)!r}); runpy.run_path({str(site)!r}); "
            f"from upms.{module} import main; raise SystemExit(main(sys.argv[1:]))")
