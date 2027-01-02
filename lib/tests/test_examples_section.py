"""dataset.yaml's `examples` (STANDARD.md §2.1): analyses that use the dataset, listed on the home page
and in USING.md."""

import shutil
from pathlib import Path

import yaml

from pdt.check import Repo
from pdt.site import build
from pdt.using import render_using

SITE = Path(__file__).parent / "fixtures" / "sites" / "pdt-fars"
EXAMPLES = [{"title": "Teen mental health", "repository": "https://github.com/example/TeenMentalHealth",
             "data_release": "data-2027-01-01", "description": "Sadness by  sexual identity."},
            {"title": "Obesity", "repository": "https://github.com/example/Obesity", "post": "https://example.org/obesity"}]


def with_examples(tmp_path, examples):
    work = tmp_path / "site"
    shutil.copytree(SITE, work)
    ds = yaml.safe_load((work / "dataset.yaml").read_text())
    if examples:
        ds["examples"] = examples
    (work / "dataset.yaml").write_text(yaml.safe_dump(ds, sort_keys=False))
    return work


def test_home_and_using_list_the_examples(tmp_path):
    work = with_examples(tmp_path, EXAMPLES)
    build(work, work / "docs", toolkit_url="https://example.org/pdt", repo_url="https://github.com/example/pdt-fars")
    home = (work / "docs" / "index.html").read_text()
    assert '<h2 id="examples">Examples</h2>' in home
    assert '<a href="https://example.org/obesity">Obesity</a>' in home
    assert 'Teen mental health (<a href="https://github.com/example/TeenMentalHealth">code</a>, data release ' \
           "data-2027-01-01). Sadness by sexual identity." in home
    using = render_using(Repo.load(work), {"pdt_version": "0.0.0", "inputs_sha256": "0" * 64})
    assert "## Examples" in using
    assert "- Obesity: https://github.com/example/Obesity (post: https://example.org/obesity)." in using
    assert "pinned to `data-2027-01-01`. Sadness by sexual identity." in using


def test_no_examples_no_section(tmp_path):
    work = with_examples(tmp_path, None)
    build(work, work / "docs", toolkit_url="https://example.org/pdt", repo_url="https://github.com/example/pdt-fars")
    assert 'id="examples"' not in (work / "docs" / "index.html").read_text()
    assert "## Examples" not in render_using(Repo.load(work), {"pdt_version": "0.0.0", "inputs_sha256": "0" * 64})
