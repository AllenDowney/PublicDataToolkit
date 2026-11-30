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
