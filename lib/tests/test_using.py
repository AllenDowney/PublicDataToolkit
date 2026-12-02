"""USING.md, the agent files' "Using the data" section and the issue forms (Task 85 step 6)."""

import yaml

from pdt.views import build
from test_load import nsfg_like  # noqa: F401  (the fixture)


def test_views_write_the_client_contract(nsfg_like):  # noqa: F811
    manifest = build(nsfg_like)
    using = (nsfg_like / "USING.md").read_text()
    assert "# Using pdt-toy" in using
    assert 'load("path/to/pdt-toy"' in using and 'table="f"' in using        # no remote, no data release
    assert "make data" in using and "(release, CASEID)" in using
    assert "| Get data for variables you know, across releases | `load` (above) |" in using
    forms = nsfg_like / ".github" / "ISSUE_TEMPLATE"
    for name in ("data-problem.yml", "link-problem.yml", "request.yml"):
        form = yaml.safe_load((forms / name).read_text())
        assert form["name"] and form["body"]
    assert "USING.md" in manifest["using"]
    skill = (nsfg_like / "agent" / "SKILL.md").read_text()
    assert "## Using the data" in skill and "from pdt import load" in skill
    assert '"wave": "r3"' in skill and "1988" not in skill                  # this dataset's waves, not another's
    index = (nsfg_like / "agent" / "index.md").read_text()
    assert index.index("## Variables across releases") < index.index("## Releases")
    assert "| `MARITAL` | r1–r3 | MAR |" in index


def test_examples_with_mixed_waves(tmp_path):
    """Waves that mix numbers and text (NLSY97: 1997-2021 and XRND) don't break the examples."""
    import pandas as pd
    from pdt.using import examples
    from pdt.check import Repo
    from test_load import make, rec
    avail = [{"wave": 2019}, {"wave": 2021}, {"wave": "XRND"}]
    root = make(tmp_path / "mix", [("v", "current", None, {None: ["ID"]}, {})],
                {("v", None): [rec("v", None, "ID", availability=avail), rec("v", None, "X", availability=avail),
                               rec("v", None, "ROUND")]},
                {("v", None): pd.DataFrame({"ID": [1], "X": [2], "ROUND": [2019]}, dtype=object)},
                dims={"wave": {"label": "round", "column": "ROUND"}})
    assert examples(Repo.load(root))["waves"] == [2019, 2021]


def test_examples_take_the_table_with_the_wave_column(tmp_path):
    """NLSY97: the person file has more variables, but only person_year has the wave column, so the
    example loads person_year (waves= on the person file would fail). Without a wave column in the
    chosen table, the example passes no waves."""
    import pandas as pd
    from pdt.using import examples
    from pdt.check import Repo
    from test_load import make, rec
    avail = [{"wave": 2021}, {"wave": 2023}]
    person = [rec("v", "person", n) for n in ("ID", "A", "B", "C", "D")]
    person_year = [rec("v", "person_year", "ID"), rec("v", "person_year", "ROUND"),
                   rec("v", "person_year", "X", availability=avail)]
    root = make(tmp_path / "panel", [("v", "current", ["person", "person_year"],
                                      {"person": ["ID"], "person_year": ["ID", "ROUND"]}, {})],
                {("v", "person"): person, ("v", "person_year"): person_year},
                {("v", "person"): pd.DataFrame({n: [1] for n in ("ID", "A", "B", "C", "D")}, dtype=object),
                 ("v", "person_year"): pd.DataFrame({"ID": [1], "ROUND": [2021], "X": [2]}, dtype=object)},
                dims={"wave": {"label": "round", "column": "ROUND"}})
    ex = examples(Repo.load(root))
    assert ex["table"] == "person_year" and ex["wave_col"] == "ROUND" and ex["waves"] == [2021, 2023]


def test_missing_by_example_names_an_example_variable():
    """Task 89: the Details' missing_by example names one of the site's example variables with a missing
    type it has, preferring inap; 0 only for a count; the bare form when no example variable has one."""
    from pdt.using import missing_by_example, missing_by_text

    def rec(types, measure=None):
        return {"measure": measure, "values": [{"code": 1, "kind": "valid"}] +
                [{"code": -i, "kind": "missing", "missing_types": [t]} for i, t in enumerate(types, 1)]}
    last = {"A": rec(["unspecified"]), "B": rec(["dk", "inap"])}
    assert missing_by_example(["A", "B"], last) == {"B": {"inap": "INAP"}}
    assert missing_by_example(["A"], last) == {"A": {"unspecified": "UNSPECIFIED"}}
    assert missing_by_example(["C"], {"C": rec(["inap"], "count")}) == {"C": {"inap": 0}}
    assert missing_by_example(["C"], {"C": rec([])}) is None
    assert missing_by_text({"B": {"inap": "INAP"}}) == '`missing_by={"B": {"inap": "INAP"}}`'
    assert missing_by_text(None) == "`missing_by={name: {type: value}}`"
