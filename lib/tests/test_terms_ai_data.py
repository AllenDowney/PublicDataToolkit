"""terms.ai_data_processing (STANDARD.md §8): the words generated files use, the schema and C9."""

import copy

import pytest

from pdt import terms as T
from pdt.check import Result, check_terms
from pdt.download import terms_text
from pdt.schemas import validators


def test_missing_or_unknown_never_reads_as_permission():
    for t in ({}, {"ai_data_processing": "unknown"}, None):
        text = T.ai_data_full(t)
        assert "not reviewed" in text and "doesn't read the data files or see individual records" in text
        assert "which a person reviewed" not in text


def test_each_value_and_note():
    assert T.ai_data_full({"ai_data_processing": "allowed"}) == \
        ("AI processing of the data files: allowed: an AI system may process the original data files, "
         "including a hosted AI service.")
    text = T.ai_data_full({"ai_data_processing": "not_allowed", "ai_data_note": "Exceptions  from\nGESIS."})
    assert "no AI system may process the original data files" in text and "Exceptions from GESIS." in text
    assert "which a person reviewed" in text
    assert "systems under the user's control" in T.ai_data_text({"ai_data_processing": "local_only"})


def test_download_says_it_unless_allowed():
    ds = {"title": "T", "terms": {"url": "u", "ai_data_processing": "local_only"}}
    assert "AI processing of the data files: local only" in terms_text(ds)
    ds["terms"]["ai_data_processing"] = "allowed"
    assert "AI processing" not in terms_text(ds)


def test_schema_requires_a_note_for_restricted():
    import yaml
    from pathlib import Path
    ds = yaml.safe_load((Path(__file__).parents[2] / "schema/examples/gss/dataset.yaml").read_text())
    v = validators()["dataset.schema.json"]
    assert not list(v.iter_errors(ds))
    bad = copy.deepcopy(ds)
    bad["terms"]["ai_data_processing"] = "restricted"
    bad["terms"].pop("ai_data_note", None)
    assert any("ai_data_note" in e.message for e in v.iter_errors(bad))
    bad["terms"]["ai_data_processing"] = "sometimes"
    assert list(v.iter_errors(bad))


class FakeRepo:
    def __init__(self, terms, root):
        self.dataset = {"terms": terms}
        self.records = self.groups = self.links = self.annotations = []
        self.sources = {}
        self.root = root


@pytest.mark.parametrize("ai, note, expect", [
    (None, None, "isn't reviewed"),
    ("unknown", None, "isn't reviewed"),
    ("not_allowed", None, "no ai_data_note"),
    ("not_allowed", "GESIS grants exceptions.", None),
    ("allowed", None, None),
])
def test_c9_reports(ai, note, expect, tmp_path):
    terms = {k: "ship" for k in ("data", "documentation", "metadata")} | {"llm_processing": "allowed"}
    if ai:
        terms["ai_data_processing"] = ai
    if note:
        terms["ai_data_note"] = note
    result = Result()
    check_terms(FakeRepo(terms, tmp_path), result)
    text = "\n".join(result.reports + result.failures)
    assert (expect in text) if expect else ("ai_data" not in text)
