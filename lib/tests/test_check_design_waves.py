"""C2 for a design weight that applies to some waves only ({name, waves}, STANDARD.md §2.1):
it needs a record only in releases whose records cover one of its waves (ATUS's HWEIGHT, which
begins in a later year, isn't missing from the releases before it)."""

from test_check_data import failures, make_data_repo, run
from test_check_replicates import with_design


def design_failures(result):
    return [f for f in failures(result, "C2") if "design names" in f]


def test_weight_for_later_waves_isnt_required_in_earlier_releases(tmp_path):
    # The toy release covers 2020 and 2021; HWEIGHT starts in 2025 and has no record.
    root = with_design(make_data_repo(tmp_path), {"weights": ["ID", {"name": "HWEIGHT", "waves": [2025]}]})
    assert design_failures(run(root)) == []


def test_weight_for_a_covered_wave_still_needs_a_record(tmp_path):
    root = with_design(make_data_repo(tmp_path), {"weights": [{"name": "HWEIGHT", "waves": [2021, 2025]}]})
    assert any("design names HWEIGHT" in f for f in design_failures(run(root)))


def test_plain_weight_is_always_required(tmp_path):
    root = with_design(make_data_repo(tmp_path), {"weights": ["NOPE"]})
    assert any("design names NOPE" in f for f in design_failures(run(root)))
