"""404.html (Task 88, fix 2): a variable's older path is sent to its page. The script runs in node,
when node is installed, with a stand-in for the browser's location and document."""

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from pdt.site import build

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sites"
NODE = shutil.which("node") or (str(Path(sys.executable).parent / "node")
                                if (Path(sys.executable).parent / "node").exists() else None)


@pytest.fixture(scope="module")
def page(tmp_path_factory):
    out = tmp_path_factory.mktemp("site") / "docs"
    build(FIXTURES / "pdt-nsfg", out, toolkit_url="https://github.com/AllenDowney/PublicDataToolkit")
    return (out / "404.html").read_text()


def go(page, path):
    """Where the script sends a browser that asked for `path`, or None."""
    script = re.search(r"<script>(.*)</script>", page, re.S).group(1)
    stub = ("var sent = null, home = {href: ''}; var document = {getElementById: function () { return home; }};"
            f"var location = {{pathname: {json.dumps(path)}, hash: '', replace: function (u) {{ sent = u; }}}};")
    out = subprocess.run([NODE, "-e", stub + script + ";console.log(JSON.stringify(sent))"],
                         capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


@pytest.mark.skipif(not NODE, reason="node isn't installed")
@pytest.mark.parametrize("path, target", [
    ("/pdt-nsfg/variables/female/CaseID.html", "/pdt-nsfg/variables/female/CASEID.html"),
    ("/pdt-nsfg/variables/male/mar1diss.html", "/pdt-nsfg/variables/male/MAR1DISS.html"),
    ("/pdt-nsfg/variables/female/CMBIRTH%401982.html", "/pdt-nsfg/variables/female/CMBIRTH.html"),
    ("/pdt-nsfg/variables/female/CMBIRTH%25401982.html", "/pdt-nsfg/variables/female/CMBIRTH.html"),
    ("/pdt-nsfg/variables/female/FMARITAL@1995.html", "/pdt-nsfg/variables/female/FMARITAL.html"),
    ("/pdt-nsfg/variables/female/NOSUCHNAME.html", None),
    ("/pdt-nsfg/releases/1982-female.htm", None),
])
def test_redirect(page, path, target):
    assert go(page, path) == target


def test_one_script_and_a_home_link(page):
    assert page.count("<script>") == 1 and 'id="home"' in page
