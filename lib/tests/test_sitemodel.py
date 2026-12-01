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


def facts_for(m, name, table=None):
    lineage = next(l for l in m.lineages if l.latest.last[2] == name and l.latest.last[1] == table)
    return m.variable_facts(lineage)


def test_variable_facts_derived(model):
    """NSFG's EVRMARRY_H: derived by the repository from EVRMARRY, which has its own page."""
    f = facts_for(model("pdt-nsfg"), "EVRMARRY_H", "female")
    assert f.key == ("2024-2025", "female", "EVRMARRY_H") and f.rec.get("derived")
    assert f.derived_inputs == ["EVRMARRY"] and f.in_several


def test_variable_facts_lineage_ends_early(model):
    """CMBIRTH's latest record is 2013-2015; its range is observed in the data."""
    f = facts_for(model("pdt-nsfg"), "CMBIRTH", "female")
    assert f.rel == "2013-2015" and f.range_observed and not f.asked


def test_variable_facts_gss(model):
    """GSS: racopen has a correction in this release and another in an earlier one; abany belongs to
    a battery; industry uses a shared code list."""
    m = model("pdt-gss")
    racopen = facts_for(m, "racopen")
    assert racopen.asked and len(racopen.applied) == 1 and len(racopen.other_corrections) == 1
    assert "battery-abdefect" in [g["id"] for g in facts_for(m, "abany").groups]
    industry = facts_for(m, "industry")
    assert industry.code_list is not None and industry.origins_shared


def test_variable_facts_labeled_outside_range(model):
    """FARS AGE: code 0, "Less than One Year", is labeled and outside the valid range."""
    f = facts_for(model("pdt-fars"), "AGE", "person")
    assert [v["code"] for v in f.outside_labeled] == [0] and not f.range_observed


def release_facts(m, rel, tab):
    r = next(r for r in m.ds["releases"] if r["id"] == rel)
    return m.release_facts(r, tab, [m.records[k] for k in m.records if k[0] == rel and k[1] == tab])


def test_release_facts_nsfg(model):
    """NSFG: 1982 is the first release, its file fixed-width with corrections; 2024-2025 the latest,
    changed from 2022-2023, with the male and pregnancy files beside it."""
    m = model("pdt-nsfg")
    first = release_facts(m, "1982", "female")
    assert first.first and not first.last and first.earlier is None and first.later == ("1988", True)
    assert first.located and first.n_corrected == 7 and first.n_rows == 7969
    last = release_facts(m, "2024-2025", "female")
    assert last.last and last.earlier == ("2022-2023", True) and last.later is None
    assert [o["id"] for o in last.other_tables] == ["male", "pregnancy"]
    assert [o["id"] for o, _ in last.referenced_by] == ["pregnancy"]
    assert last.example_names[0] == "CASEID" and "WGT2024_2025" in last.example_names


def test_release_facts_cps_and_nlsy97(model):
    """CPS ASEC's person file points to its household and family; NLSY97's person_year file is
    reshaped from one row per person, and keyed on PUBID and SURVEY_YEAR."""
    cps = release_facts(model("pdt-cps-asec"), "2025", "person")
    assert cps.key == ["PH_SEQ", "P_SEQ"] and {"household", "family"} <= {x.get("table") for x in cps.references}
    nlsy = release_facts(model("pdt-nlsy97"), "1997-2023", "person_year")
    assert nlsy.reshaped and nlsy.key == ["PUBID", "SURVEY_YEAR"] and nlsy.design["table"] == "person"


def test_release_facts_gss(model):
    """The GSS's cumulative file: waves in a column, rows counted from the identifier, corrections
    confirmed and proposed."""
    f = release_facts(model("pdt-gss"), "7224r3a", None)
    assert f.respondent_rows and f.waves and f.wave_column == "year"
    assert f.n_corrected == f.n_confirmed + f.n_proposed and f.n_proposed >= 1


def test_using_facts(model):
    """The Using page's facts: the GSS's data file is downloaded by hand; NSFG's examples stack two
    releases and its records have an imputation flag; NLSY97's file is reshaped from wide columns."""
    gss = model("pdt-gss").using_facts()
    assert gss.multi and gss.manual_data and gss.show_missing_codes and gss.tab is None
    nsfg = model("pdt-nsfg").using_facts()
    assert nsfg.examples["earlier"] and nsfg.stack_var in nsfg.examples["vars"]
    assert nsfg.located and nsfg.flags and nsfg.same_name_links and "dk" in nsfg.missing_used
    nlsy = model("pdt-nlsy97").using_facts()
    assert nlsy.reshaped and not nlsy.multi and nlsy.decimals == ["SAMPLING_WEIGHT_CC"]


def test_releases_caution(model):
    """CPS ASEC's wave caution applies to combining releases, since each release is one year; the NSFG
    declares none, and the GSS's years are a column, where a caution would go beside the Years table."""
    c = model("pdt-cps-asec").releases_caution
    assert c and "only fifty percent of the sample is included in two consecutive years" in c and "\n" not in c
    assert model("pdt-nsfg").releases_caution is None and model("pdt-gss").releases_caution is None


def test_old_paths(model):
    """The NSFG's older page paths go to the variable's page: a lineage alias (1982's CMBIRTH before it
    was linked across the gap) has an alias page, and the map for 404.html holds the publisher's
    spelling, case aside (CaseID), and a name@release page. A name in several lineages (CES's caseid)
    maps by release."""
    m = model("pdt-nsfg")
    assert m.aliases["variables/female/CMBIRTH@1982.html"] == "variables/female/CMBIRTH.html"
    old = m.old_paths()
    assert old["variables/female/caseid"] == "variables/female/CASEID.html"
    assert old["variables/female/cmbirth@1982"] == "variables/female/CMBIRTH.html"
    assert old["variables/female/agebaby1"] == "variables/female/AGEBABY1.html"
    ces = model("pdt-ces").old_paths()["variables/common/caseid"]
    assert ces["2022"] == "variables/common/caseid@2022.html" and ces["2024"] == "variables/common/caseid.html"


def test_concepts(model):
    """The NSFG's declared concepts, each member with its variable's page, in release order; other
    fixture sites declare none."""
    cs = {c["id"]: c for c in model("pdt-nsfg").concepts()}
    assert set(cs) == {"interview_date", "birth_date", "first_marriage_date", "age_at_interview"}
    m = cs["interview_date"]["members"]
    assert m[0]["release"] == "1982" and m[0]["name"] == "R7_CM_H" and m[0]["path"] == "variables/female/R7_CM_H.html"
    assert all(x["path"] for c in cs.values() for x in c["members"])
    assert model("pdt-gss").concepts() == []


def test_derived_lineage(model):
    """EVRMARRY_H is the NSFG repository's own variable in every release; FMARITAL is NCHS's."""
    m = model("pdt-nsfg")
    by_name = {m.records[l.latest.last]["name"]: l for l in m.lineages if l.latest.last[1] == "female"}
    assert m.is_derived(by_name["EVRMARRY_H"]) and m.is_derived(by_name["FIRST_MARRIAGE_CM_H"])
    assert not m.is_derived(by_name["FMARITAL"]) and not m.is_derived(by_name["CASEID"])


def test_examples_prefer_the_publishers_variables(model):
    """The NSFG's Using examples are NCHS's variables, not the repository's derived MAREND01_H."""
    m = model("pdt-nsfg")
    ex = m.examples()
    assert ex["vars"] and not any(m.records[(ex["rel"], ex["tab"], v)].get("derived") for v in ex["vars"])
