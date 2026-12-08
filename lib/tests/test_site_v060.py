"""Site changes for PublicDataToolkit v0.6.0 (alpha round 2, §2.6)."""

import json

from pdt import site
from test_site_v028 import link, read, three_release_repo, var


def test_a_fact_the_newest_record_lacks_comes_from_the_latest_that_has_it(tmp_path):
    """Orange's finding 4: CDC's 2025 guide has no description of the weight, so the page lost it. The page
    shows the latest release's that has one, naming that release; the table shard names it too."""
    recs = [var("r1", "wt", description="The final weight, old."),
            var("r2", "wt", description="The final weight.", notes=["Scaled to the sample size."]), var("r3", "wt")]
    root = three_release_repo(tmp_path, recs, [link("r1", "wt", "r2", "wt", "same_item"),
                                               link("r2", "wt", "r3", "wt", "same_item")])
    site.build(root)
    page = read(root, "variables/wt.html")
    assert "r2 documentation; its r3 documentation gives none." in page
    section = page.split("<h2>Description</h2>")[1].split("<h2>")[0]
    assert "The final weight." in section and "old" not in section
    assert "r2 documentation; its r3 documentation has none." in page and "Scaled to the sample size." in page
