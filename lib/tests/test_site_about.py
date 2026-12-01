"""The About and Using this site pages, the nav links and the terms notice in every footer (Task 74)."""

import json

import pytest

from pdt import site, vocab
from pdt.site import md_blocks
from test_check import DATASET, make_repo, write_jsonl

NOTICE = "Source: Toy Publisher, Toy Survey. Not endorsed by Toy Publisher."


def dataset(**changes):
    d = json.loads(json.dumps(DATASET))
    d["terms"]["notice"] = NOTICE
    d["citation"] = "Toy Publisher. Toy Survey, 2024."
    d.update(changes)
    return d


@pytest.fixture
def root(tmp_path):
    r = make_repo(tmp_path, dataset=dataset())
    write_jsonl(r / "metadata" / "links.jsonl", [])
    return r


def build(root, **kw):
    kw.setdefault("repo_url", "")
    return site.build(root, **kw)


def read(root, path):
    return (root / "docs" / path).read_text()


def test_pages_exist_and_every_page_links_them(root):
    m = build(root)
    assert "about.html" in m["files"] and "using.html" in m["files"]
    # 404.html is served at whatever path was missing, so it has no relative links (test_site_not_found)
    pages = [f for f in m["files"] if f.endswith(".html") and f != "404.html"]
    for f in pages:
        text = read(root, f)
        up = "../" * f.count("/")
        assert f'<a href="{up}about.html">About</a>' in text, f
        assert f'<a href="{up}using.html">Using pdt-' in text, f
        if f == "index.html":                                     # the home page says it once, in Source and terms
            assert text.count(NOTICE) == 1 and NOTICE not in text.split("<footer>")[1]
        else:
            assert NOTICE in text.split("<footer>")[1], f        # the notice in every other footer


def test_footer_without_notice_gives_the_terms_page(tmp_path):
    root = make_repo(tmp_path)
    build(root)
    assert '’s data: <a href="https://example.org/terms">' in read(root, "index.html").split("<footer>")[1]


def test_about(root):
    build(root)
    text = read(root, "about.html")
    assert "built with AI assistance" in text and "has not reviewed or endorsed it" in text
    assert f'<div class="notice-box">{NOTICE}</div>' in text
    assert "Toy Publisher. Toy Survey, 2024." in text and "pdt-toy: documentation and data for the" in text
    assert "Reviewed by" not in text                     # no personal names (Task 80, guideline 10)
    assert vocab.TOOLKIT_URL in text
    assert "the issue tracker of the repository <code>pdt-toy</code>" in text
    assert "<h2>Notes</h2>" not in text


def test_about_terms_basis_is_a_dated_judgment(root):
    import yaml
    path = root / "dataset.yaml"
    ds = yaml.safe_load(path.read_text())
    assert "basis" not in ds["terms"]
    build(root)
    assert "<p>A judgment" not in read(root, "about.html")       # no basis, no claimed reason to share
    ds["terms"]["basis"] = "Public domain, with attribution."
    ds["terms"]["reviewed_on"] = "2026-01-02"
    path.write_text(yaml.safe_dump(ds))
    build(root)
    text = read(root, "about.html")
    assert "<p>A judgment, 2026-01-02: Public domain, with attribution. This is pdt-toy" in text


def test_about_urls_are_configurable(root):
    build(root, toolkit_url="https://example.org/pdt", repo_url="https://github.com/someone/pdt-toy")
    text = read(root, "about.html")
    assert "https://example.org/pdt" in text and vocab.TOOLKIT_URL not in text
    assert 'href="https://github.com/someone/pdt-toy/issues"' in text


def test_agent_notes_are_about_notes(root):
    (root / "AGENT_NOTES.md").write_text("# Rounds\n\n*By a tester.*\n\n- Rounds were **annual**:\n"
                                         "  1. first\n  2. second\n- See [NLS](https://example.org/nls).\n")
    build(root)
    text = read(root, "about.html")
    assert "<h2>Notes</h2>" in text and "<h3>Rounds</h3>" in text and "<em>By a tester.</em>" in text
    assert "<ol><li>first</li><li>second</li></ol>" in text and '<a href="https://example.org/nls">NLS</a>' in text
    assert "AGENT_NOTES.md" in read(root, "using.html")


def test_using_shows_only_what_the_dataset_uses(root):
    """The Using page (planning/site_drafts/nsfg_using.md) lists only the missing types and link
    relations this dataset uses, in plain words, with no counts; examples come from the records."""
    build(root)
    text = read(root, "using.html")
    for anchor in ("setup", "data", "extract", "switching", "page", "missing", "reference"):
        assert f'id="{anchor}"' in text, anchor
    assert "<code>dk</code>" in text and "The respondent didn\u2019t know" in text
    assert "<code>not_available</code>" not in text and "<code>unspecified</code>" not in text
    assert "<td>1</td>" not in text                      # no counts (guideline 9)
    assert "<code>agent/</code>: <code>SKILL.md</code>" in text and "from pdt.search import Index, search" in text
    assert "Python 3.10 or later" in text and "Switching from your own code" in text


def test_using_data_section_follows_the_terms(tmp_path):
    for d in ("a", "b"):
        (tmp_path / d).mkdir()
    root = make_repo(tmp_path / "a", dataset=dataset())
    build(root)
    assert "downloads Toy Publisher\u2019s public files" in read(root, "using.html") or \
        "public files and converts them" in read(root, "using.html")
    d = dataset()
    d["terms"]["data"] = "build-only"
    root = make_repo(tmp_path / "b", dataset=d)
    build(root)
    text = read(root, "using.html")
    assert "doesn\u2019t distribute Toy Publisher\u2019s data" in text and "scripts/extract.py" not in text
    assert "from pdt.extract import extract" in text
    (root / "scripts").mkdir()
    (root / "scripts" / "extract.py").write_text("")
    build(root)
    assert "python scripts/extract.py --release r1" in read(root, "using.html")


def test_md_blocks():
    assert md_blocks("Plain `x` and *it*.\n\nNext.") == "<p>Plain <code>x</code> and <em>it</em>.</p>\n<p>Next.</p>"
    assert md_blocks("```\n<a>\n```") == "<pre>&lt;a&gt;</pre>"
    assert md_blocks("- a\n  continued\n- b") == "<ul><li>a continued</li><li>b</li></ul>"


def test_vocab_is_a_generator_module():
    from pdt.views import GENERATOR_MODULES
    assert "vocab.py" in GENERATOR_MODULES
