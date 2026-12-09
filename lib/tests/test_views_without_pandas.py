"""`pdt views` runs where only the metadata tools are installed: a site's Pages workflow installs the
toolkit without its `data` extra. v0.6.0's USING examples imported pdt.loader, which needs pandas, and
pdt-gss's deploy failed. These tests build every fixture site's views with pandas unavailable."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

LIB = Path(__file__).resolve().parents[1]
SITES = sorted(p for p in (Path(__file__).parent / "fixtures" / "sites").iterdir() if p.is_dir())

BLOCKED = ("import sys; sys.modules['pandas'] = None; sys.modules['pyarrow'] = None; "
           "from pdt.cli import main; sys.argv = ['pdt', 'views', sys.argv[1]]; main()")


@pytest.mark.parametrize("site", SITES, ids=[s.name for s in SITES])
def test_views_build_without_pandas(site, tmp_path):
    repo = tmp_path / site.name
    shutil.copytree(site, repo)
    r = subprocess.run([sys.executable, "-c", BLOCKED, str(repo)], env={"PYTHONPATH": str(LIB)},
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    assert (repo / "USING.md").exists() and (repo / "agent" / "SKILL.md").exists()


def test_using_does_not_import_loader():
    src = (LIB / "pdt" / "using.py").read_text()
    assert "from .loader" not in src
