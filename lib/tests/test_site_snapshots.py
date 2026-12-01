"""Snapshot tests of the site generator (Task 82, planning/v03_refactor.md, Part 3).

Each fixture site (lib/tests/fixtures/sites/, made by fixtures/make_site_fixtures.py) is built, and a
chosen set of its pages, reduced to text, is compared with the committed snapshot in
lib/tests/snapshots/<site>/<page>.txt. A difference fails and prints the diff; accept a reviewed change
with `pytest lib/tests/test_site_snapshots.py --update-snapshots`.

The pages are chosen for coverage, about ten per site, so a diff stays small enough to read.
"""

import difflib
import html
import re
import shutil
from pathlib import Path

import pytest

from pdt.site import build

HERE = Path(__file__).resolve().parent
FIXTURES = HERE / "fixtures" / "sites"
SNAPSHOTS = HERE / "snapshots"
TOOLKIT = "https://github.com/AllenDowney/PublicDataToolkit"

PAGES = {
    "pdt-nsfg": [
        "index.html", "about.html", "using.html", "releases/1982-female.html", "releases/2024-2025-female.html",
        "changes/2017-2019--2022-2023.html", "changes/2022-2023--2024-2025.html",
        "variables/female/CASEID.html",           # a standard name, NCHS's spelling in one release
        "variables/female/FMARITAL.html",
        "variables/female/AGEBABY1.html",         # implied decimals that end in 2015-2017
        "variables/female/CMBIRTH.html",          # a lineage merged across a gap
        "variables/female/EVRMARRY_H.html",       # a derived variable
        "variables/female/FIRST_MARRIAGE_CM_H.html",
        "variables/male/FMARITAL.html",
        "variables/female/CMBIRTH@1982.html",     # an alias page for a lineage alias (Task 88)
        "404.html",                               # sends older paths to the variable's page (Task 88)
    ],
    "pdt-gss": [
        "index.html", "about.html", "using.html", "groups.html", "groups/battery-abcon1.html",
        "changes/7224r3--7224r3a.html", "releases/7224r3a.html",
        "variables/abany.html",                   # ballots
        "variables/racopen.html",                 # a correction
        "variables/strvbias.html",                # a rename
        "variables/vote_ts.html",                 # built from yearly items
        "variables/industry.html",                # a shared code list
        "variables/year.html",
    ],
    "pdt-cps-asec": [
        "index.html", "about.html", "using.html", "releases/2025-person.html", "releases/2025-household.html",
        "changes/2021--2022.html", "variables/person/A_AGE.html", "variables/person/PERLIS.html",
        "variables/person/MARSUPWT.html", "variables/household/H_SEQ.html", "variables/family/FTYPE.html",
    ],
    "pdt-nlsy97": [
        "index.html", "about.html", "using.html", "variables.html", "groups/array-mar-status.html",
        "releases/1997-2023-person.html", "releases/1997-2023-person_year.html",
        "variables/person/KEY!SEX.html", "variables/person/MAR_STATUS_1994.01.html",
    ],
    "pdt-fars": [
        "index.html", "about.html", "using.html", "changes/2017--2024.html", "releases/2024-person.html",
        "variables/accident/WEATHER.html", "variables/accident/LGT_COND.html", "variables/person/AGE.html",
        "variables/person/SEAT_POS.html",
    ],
    "pdt-ces": [
        "index.html", "about.html", "using.html", "changes/2024--cumulative.html",
        "releases/cumulative-cumulative.html", "releases/2024-common.html", "variables/common/CC24_301.html",
    ],
}


def text_of(page_html):
    """A page as text: blocks on their own lines, tags dropped, the generator's version and input hash
    blanked (they change with every release of the toolkit, not with the pages)."""
    s = re.sub(r"<!--.*?-->", "", page_html, flags=re.S)
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", s, flags=re.S)
    s = re.sub(r"<(br|/p|/li|/h[1-6]|/tr|/div|/pre|/summary|/dt|/dd)\b[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"\b(library|pdt|PublicDataToolkit|version) v?\d+\.\d+\.\d+\b", r"\1 <version>", s)
    s = re.sub(r"\b[0-9a-f]{64}\b", "<sha256>", s)
    lines = [" ".join(line.split()) for line in s.splitlines()]
    return "\n".join(line for line in lines if line) + "\n"


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    cache = {}

    def get(site):
        if site not in cache:
            work = tmp_path_factory.mktemp(site)
            shutil.copytree(FIXTURES / site, work, dirs_exist_ok=True)
            build(work, work / "docs", toolkit_url=TOOLKIT, repo_url=f"https://github.com/AllenDowney/{site}")
            cache[site] = work / "docs"
        return cache[site]
    return get


@pytest.mark.parametrize("site,page", [(s, p) for s, pages in PAGES.items() for p in pages])
def test_page(site, page, built, request):
    path = built(site) / page
    assert path.exists(), f"{site} has no page {page}; update PAGES"
    got = text_of(path.read_text())
    snap = SNAPSHOTS / site / (page.replace("/", "__") + ".txt")
    if request.config.getoption("--update-snapshots") or not snap.exists():
        snap.parent.mkdir(parents=True, exist_ok=True)
        snap.write_text(got)
        if not request.config.getoption("--update-snapshots"):
            pytest.skip(f"wrote a new snapshot {snap.relative_to(HERE)}; review and commit it")
        return
    want = snap.read_text()
    if got != want:
        diff = "".join(difflib.unified_diff(want.splitlines(True), got.splitlines(True),
                                            f"snapshot {site}/{page}", "now", n=1))
        pytest.fail(f"{site}/{page} differs from its snapshot (accept with --update-snapshots):\n{diff[:6000]}")


@pytest.mark.parametrize("site", list(PAGES))
def test_using_md(site, tmp_path, request):
    """USING.md, the client's contract (pdt.using), which the site's pages don't show. The fixtures
    have no git remote or data tag, so it uses the placeholder repository and a local build."""
    from pdt.check import Repo
    from pdt.using import render_using
    shutil.copytree(FIXTURES / site, tmp_path / site)
    got = render_using(Repo.load(tmp_path / site), {"pdt_version": "0.0.0", "inputs_sha256": "0" * 64})
    snap = SNAPSHOTS / site / "USING.md.txt"
    if request.config.getoption("--update-snapshots") or not snap.exists():
        snap.parent.mkdir(parents=True, exist_ok=True)
        snap.write_text(got)
        return
    if got != snap.read_text():
        diff = "".join(difflib.unified_diff(snap.read_text().splitlines(True), got.splitlines(True),
                                            f"snapshot {site}/USING.md", "now", n=1))
        pytest.fail(f"{site}/USING.md differs from its snapshot (accept with --update-snapshots):\n{diff[:6000]}")
