"""`pdt views` runs where only the metadata tools are installed (a site's Pages workflow installs the
toolkit without its data extra). v0.6.0's USING examples imported pdt.loader, which needs pandas, and
pdt-gss's deploy failed."""
import subprocess
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[1]


def test_views_modules_import_without_pandas():
    code = ("import sys; sys.modules['pandas'] = None; "
            "import pdt.views, pdt.using, pdt.design, pdt.site; "
            "from pdt.design import replicate_info")
    r = subprocess.run([sys.executable, "-c", code], env={"PYTHONPATH": str(LIB)}, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_using_does_not_import_loader():
    src = (LIB / "pdt" / "using.py").read_text()
    assert "from .loader" not in src
