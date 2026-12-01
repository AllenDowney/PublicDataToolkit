"""The site's facts, tested without building pages (Task 82, planning/v03_refactor.md, Part 2): the
facts each page states, from pdt.sitemodel.SiteModel on the snapshot fixtures. They don't depend on
wording; a change of wording shows up in the snapshots instead."""

from pathlib import Path

import pytest

from pdt.sitemodel import SiteModel

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "sites"


@pytest.fixture(scope="module")
def model():
    cache = {}

    def get(site):
        if site not in cache:
            cache[site] = SiteModel(FIXTURES / site)
        return cache[site]
    return get


def names(items):
    return [i["name"] for i in items]


def test_kinds_of_release(model):
    """FARS's releases are years, none a revision; the GSS's are revisions of a cumulative file whose
    years are a column; the NSFG's are survey periods."""
    fars, gss, nsfg = model("pdt-fars"), model("pdt-gss"), model("pdt-nsfg")
    assert not fars.revised_releases and not fars.waves_in_file and not fars.survey
    assert gss.revised_releases and gss.waves_in_file
    assert not nsfg.revised_releases and not nsfg.waves_in_file
    assert nsfg.order[0] == "1982" and nsfg.order[-1] == "2024-2025"


def test_design_in_another_file(model):
    """NLSY97's person_year file: its weight is local; its strata and PSU are in the person file,
    joined on PUBID."""
    m = model("pdt-nlsy97")
    d = m.design_of("1997-2023", "person_year")
    assert names(d["weights"]) == ["SAMPLING_WEIGHT_CC"] and not d["weights"][0]["elsewhere"]
    assert names(d["strata"]) == ["VSTRAT"] and d["strata"][0]["elsewhere"]
    assert names(d["psu"]) == ["VPSU"] and d["psu"][0]["elsewhere"]
    assert d["table"] == "person" and d["key"] == ["PUBID"]
    ids, weights, sp, _ = m.file_examples("1997-2023", "person_year")
    assert ids == ["PUBID", "SURVEY_YEAR"] and weights == ["SAMPLING_WEIGHT_CC"] and sp == []


def test_composite_key_and_weight(model):
    """CPS ASEC's person file: a two-column key, one weight, no strata or PSU."""
    ids, weights, sp, d = model("pdt-cps-asec").file_examples("2025", "person")
    assert ids == ["PH_SEQ", "P_SEQ"] and weights == ["MARSUPWT"] and sp == []
    assert d["strata"] == [] and d["psu"] == []


def test_nsfg_design_and_pages(model):
    m = model("pdt-nsfg")
    ids, weights, sp, _ = m.file_examples("2024-2025", "female")
    assert ids == ["CASEID"] and weights == ["WGT2024_2025"] and sp == ["VEST", "VECL"]
    # one page per variable across releases, under its name across releases
    assert m.var_path("2022-2023", "female", "CASEID") == "variables/female/CASEID.html"
    assert m.var_path("1982", "female", "CMBIRTH") == m.var_path("2013-2015", "female", "CMBIRTH")
    assert m.var_path("1982", "female", "EVRMARRY_H") == m.var_path("2024-2025", "female", "EVRMARRY_H")


def test_changes_between_releases(model):
    """Adjacent NSFG releases: what was added, removed or changed, by name and table."""
    m = model("pdt-nsfg")
    added, removed, changed = m.changes("2022-2023", "2024-2025")
    assert any(name == "WGT2024_2025" for _, name in added)
    assert any(name in ("NCHILDHH", "BABYSEX") for _, name in removed)
