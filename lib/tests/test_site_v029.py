"""Task 81, v0.2.9 (blue's part): codes relabeled as others were added are flagged and ranked first;
codes listed only when they occur aren't reported as added or dropped; text columns are named for CSV
readers; counts by wave when the codes' meanings change between waves; a caution and partial waves
beside a Years table; the module group kind."""

from pdt import site
from test_check import DATASET, PUBLISHER, SOURCES, make_repo, write_jsonl
from test_site_v028 import link, read, releases, three_release_repo, var


def valid(code, label, n=None):
    v = {"code": code, "label": label, "kind": "valid"}
    return v if n is None else dict(v, n=n)


def test_codes_relabeled_beside_added_codes_are_flagged(tmp_path):
    """HINTS HHInc: hints7 splits "$75,000 or More" into 5 and 6, so 5 means something else."""
    a = [valid(1, "Under $20,000"), valid(5, "$75,000 or More")]
    b = [valid(1, "Under $20,000"), valid(5, "$75,000 to < $100,000"), valid(6, "$100,000 or More")]
    recs = [var("r1", "inc", values=a), var("r2", "inc", values=b),
            var("r1", "q2", values=[valid(1, "Yes")]), var("r2", "q2", values=[valid(1, "Yes"), valid(2, "No")])]
    root = three_release_repo(tmp_path, recs, [link("r1", "inc", "r2", "inc", "codes_changed", "labels_changed"),
                                               link("r1", "q2", "r2", "q2", "codes_changed", "labels_changed")])
    site.build(root)
    changes = read(root, "changes/r1--r2.html")
    assert "codes relabeled as others were added" in changes
    assert changes.index(">inc<") < changes.index(">q2<")        # ranked with renumbered codes
    assert "5 is “$75,000 or More” in r1 and “$75,000 to &lt; $100,000” in r2" in changes


def test_added_missing_code_isnt_a_relabel(tmp_path):
    a = [valid(1, "Yes"), valid(2, "No")]
    b = [valid(1, "Yes"), valid(2, "No (not now)"), {"code": -7, "label": "Skipped", "kind": "missing",
                                                     "missing_types": ["skipped"], "origin": PUBLISHER}]
    recs = [var("r1", "q1", values=a), var("r2", "q1", values=b)]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r2", "q1", "codes_changed")])
    site.build(root)
    assert "codes relabeled as others were added" not in read(root, "changes/r1--r2.html")


def test_codes_listed_only_when_they_occur_arent_added_or_dropped(tmp_path):
    sources = {"sources": [dict(SOURCES["sources"][0], lists_only_occurring_codes=True)]}
    # 1 case in 500 in r1: zero in r2 is plausible by chance, so r2's list doesn't drop it.
    recs = [var("r1", "q1", values=[valid(1, "Yes", 499), valid(2, "No", 1)]),
            var("r2", "q1", values=[valid(1, "Yes", 500)])]
    root = three_release_repo(tmp_path, recs, [link("r1", "q1", "r2", "q1")])
    (root / "sources.yaml").write_text(__import__("yaml").safe_dump(sources))
    site.build(root)
    page = read(root, "variables/q1.html")
    assert "codes dropped" not in page.lower()
    changes = root / "docs" / "changes" / "r1--r2.html"
    assert not changes.exists() or "codes dropped" not in changes.read_text()


def test_text_columns_are_named_on_using(tmp_path):
    recs = [var("r1", "iucr", storage_type="string"), var("r1", "beat", storage_type="string"),
            var("r1", "n", storage_type="int32")]
    root = make_repo(tmp_path, variables=recs, groups=[], corrections=[])
    site.build(root)
    using = read(root, "using.html")
    assert "<code>iucr</code>, <code>beat</code>" in using and "<code>n</code>," not in using
    assert "dtype={&quot;iucr&quot;: str, &quot;beat&quot;: str}" in using or 'dtype={"iucr": str, "beat": str}' in using


def test_counts_by_wave_table(tmp_path):
    """NLSY97 RNI 92: "Technical problem" until 2002, "Gatekeeper refusal" after."""
    vals = [dict(valid(1, "Interviewed"), counts=[{"wave": 2001, "n": 90}, {"wave": 2003, "n": 80}]),
            dict(valid(92, "Technical problem; Gatekeeper refusal"), counts=[{"wave": 2001, "n": 3}, {"wave": 2003, "n": 7}])]
    root = make_repo(tmp_path, variables=[var("r1", "RNI", values=vals)], groups=[], corrections=[])
    site.build(root)
    page = read(root, "variables/RNI.html")
    assert "Cases by wave" in page
    i = page.index(">2001<")
    assert ">2003<" in page[i:] and ">90<" in page[i:] and ">7<" in page[i:]


def test_years_table_caution_and_partial_wave(tmp_path):
    """Chicago: counts are the portal's on the snapshot date, and 2026 is partial."""
    ds = dict(DATASET, dimensions={"wave": {"label": "year", "caution": "Counts are the portal's on the snapshot date."}},
              releases=[dict(releases("r1")[0], partial_waves=[{"wave": 2026, "note": "through the snapshot date"}])])
    q = var("r1", "q1", availability=[{"wave": 2025, "n": 10}, {"wave": 2026, "n": 4}])
    root = make_repo(tmp_path, dataset=ds, variables=[q], groups=[], corrections=[])
    site.build(root)
    page = read(root, "variables/q1.html")
    assert "2026 (partial)" in page and "2025 (partial)" not in page
    assert "Counts are the portal&#x27;s on the snapshot date." in page or "Counts are the portal’s" in page \
        or "Counts are the portal's on the snapshot date." in page
    assert "2026 is partial: through the snapshot date" in page


def test_years_table_without_caution_is_unchanged(tmp_path):
    q = var("r1", "q1", availability=[{"wave": 2025, "n": 10}])
    root = make_repo(tmp_path, variables=[q], groups=[], corrections=[])
    site.build(root)
    assert "(partial)" not in read(root, "variables/q1.html")


def test_module_group_kind(tmp_path):
    groups = [{"id": "m1", "kind": "module", "label": "Weighting module", "members": [{"name": "q1"}],
               "origin": PUBLISHER}]
    root = make_repo(tmp_path, variables=[var("r1", "q1")], groups=groups, corrections=[])
    site.build(root)
    assert any("topical modules of the questionnaire" in p.read_text() for p in (root / "docs").rglob("*.html"))


def test_two_histories_with_one_name_each_on_its_own_page(tmp_path):
    """BRFSS: ALCDAY4 of 2016–2022 (renamed from ALCDAY5) and an unconnected ALCDAY4 in 2023."""
    ds = dict(DATASET, dimensions={"wave": {"label": "year"}},
              releases=[dict(r, waves=[int(r["id"])]) for r in releases("2022", "2023")])
    recs = [var("2022", "ALCDAY4", values=[valid(888, "None (old)")], availability=[{"wave": 2022, "n": 5}]),
            var("2023", "ALCDAY4", values=[valid(888, "None (new)")], questions=[{"text": "New?"}],
                availability=[{"wave": 2023, "n": 5}])]
    root = make_repo(tmp_path, dataset=ds, variables=[], groups=[], corrections=[])
    for rel in ("2022", "2023"):
        write_jsonl(root / "metadata" / "releases" / rel / "variables.jsonl", [r for r in recs if r["release"] == rel])
    old = {"id": "ALCDAY4-2016", "name": "ALCDAY4", "names": [{"name": "ALCDAY4", "waves": {"from": 2016, "to": 2022}}],
           "periods": [{"from": 2016, "to": 2022}], "origin": PUBLISHER, "attributes": [{"label": "OLDLABEL", "codes": [888]}]}
    new = {"id": "ALCDAY4", "name": "ALCDAY4", "names": [{"name": "ALCDAY4", "waves": {"from": 2023, "to": 2023}}],
           "periods": [{"from": 2023, "to": 2023}], "origin": PUBLISHER, "attributes": [{"label": "NEWLABEL", "codes": [888]}]}
    write_jsonl(root / "metadata" / "histories.jsonl", [new, old])
    site.build(root)
    pages = {p.name: p.read_text() for p in (root / "docs" / "variables").glob("ALCDAY4*.html")}
    assert len(pages) == 2
    latest = pages.pop("ALCDAY4.html")
    assert "NEWLABEL" in latest and "OLDLABEL" not in latest
    (other,) = pages.values()
    assert "OLDLABEL" in other and "NEWLABEL" not in other
