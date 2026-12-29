"""Tests for the `similar` filter, --order-similar and pdt embed (Task 98), with a fake encoder
in place of the model: a bag of words hashed into a small vector."""

import hashlib
import json

import pytest

np = pytest.importorskip("numpy")

from pdt import embed  # noqa: E402
from pdt.check import Repo  # noqa: E402
from pdt.cli import main  # noqa: E402
from pdt.search import Index, order_by_similarity, search  # noqa: E402
from test_catalog import PUB, repo, var  # noqa: E402

CALLS = []


def fake_encoder(texts, is_query):
    CALLS.append((len(texts), is_query))
    out = np.zeros((len(texts), 64), np.float32)
    for i, t in enumerate(texts):
        for w in t.lower().replace("?", " ").split():
            out[i, int(hashlib.md5(w.encode()).hexdigest(), 16) % 64] += 1
        out[i] /= np.linalg.norm(out[i]) or 1
    return out


@pytest.fixture
def toy(tmp_path, monkeypatch):
    monkeypatch.setenv("PDT_CACHE", str(tmp_path / "cache"))
    monkeypatch.setattr(embed, "_encoder", fake_encoder)
    CALLS.clear()
    feelings = {"id": "subject-feelings", "kind": "subject", "label": "Feelings", "origin": PUB,
                "members": [{"name": "sad"}, {"name": "lonely"}, {"name": "happy"}]}
    return repo(tmp_path / "pdt-t", "t", [
        var("sad", "Felt sad", "How often did you feel sad"),
        var("lonely", "Felt lonely", "How often did you feel lonely"),
        var("happy", "General happiness", "Taken all together, how happy are you"),
        var("income", "Family income", "What was your total family income"),
        var("cappun", "Death penalty", "Favor or oppose the death penalty for murder"),
    ], groups=[feelings])


def index_of(root):
    return Index.from_repo(Repo.load(root))


def test_text_is_label_question_and_valid_answers():
    rec = {"label": "Felt sad", "questions": [{"text": "How often?"}],
           "values": [{"code": 1, "label": "often", "kind": "valid"},
                      {"code": 9, "label": "no answer", "kind": "missing"}]}
    assert embed.text(rec) == "Felt sad\nHow often?\nAnswers: often"


def test_text_adds_the_labels_of_module_groups():
    groups = [{"id": "module-health", "kind": "module", "label": "Health", "members": [{"name": "sad"}]},
              {"id": "module-core", "kind": "module", "label": "Core", "members": [{"name": "sad"}]},
              {"id": "subject-feelings", "kind": "subject", "label": "Feelings", "members": [{"name": "sad"}]}]
    recs = [{"name": "sad", "label": "Felt sad"}, {"name": "happy", "label": "Happy"}]
    assert embed.texts(recs, groups) == ["Felt sad\nModule: Health; Core", "Happy"]


def test_similar_selects_the_top_n_and_is_approximate(toy):
    res = search(index_of(toy), {"similar": {"query": "feel sad", "top": 2}})
    assert res.label == "approximate"
    assert [rec["name"] for _, _, rec in res.matches][0] == "sad"
    assert len(res.matches) == 2 and res.scores == sorted(res.scores, reverse=True)
    out = res.to_dict()
    assert "similarity" in out["results"][0] and out["count"] == 2
    assert any("most similar" in n for n in out["notes"])


def test_similar_ranks_only_what_the_other_keys_select(toy):
    res = search(index_of(toy), {"subject": "Feelings", "similar": "death penalty"})
    assert {rec["name"] for _, _, rec in res.matches} == {"sad", "lonely", "happy"}
    assert res.label == "approximate"


def test_ordering_keeps_the_label_and_drops_nothing(toy):
    idx = index_of(toy)
    plain = search(idx, {"subject": "Feelings"})
    ordered = order_by_similarity(idx, plain, "how often did you feel lonely")
    assert ordered.label == plain.label == "complete"
    assert len(ordered.matches) == len(plain.matches)
    assert ordered.matches[0][2]["name"] == "lonely"
    assert any("doesn't change the label" in n for n in ordered.notes)


def test_vectors_are_cached_and_reembedded_when_text_changes(toy):
    idx = index_of(toy)
    recs = [rec for _, _, rec in idx.entries]
    _, n1 = embed.vectors("t", recs)
    _, n2 = embed.vectors("t", recs)
    assert (n1, n2) == (5, 0)
    recs[0] = dict(recs[0], label="Felt very sad")
    _, n3 = embed.vectors("t", recs)
    assert n3 == 1
    assert embed.cache_path("t").exists()


@pytest.mark.parametrize("spec", ["", "  ", {"top": 3}, {"query": "x", "top": 0},
                                  {"query": "x", "top": "5"}, {"query": "x", "extra": 1}, 7])
def test_bad_similar_specs(toy, spec):
    with pytest.raises(ValueError):
        search(index_of(toy), {"similar": spec})


def test_cli_embed_and_order_similar(toy, capsys):
    assert main(["embed", str(toy)]) == 0
    assert "5 distinct texts; 5 embedded now" in capsys.readouterr().out
    assert main(["search", str(toy), "--filter", '{"subject": "Feelings"}', "--order-similar",
                 "general happiness", "--names"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["completeness"] == "complete" and out["names"][0] == "happy" and out["count"] == 3
