"""natural_code: a total order, so pages built from sets of codes don't change from run to run."""

from pdt.sitecommon import natural_code


def test_codes_that_tie_by_value_sort_by_text():
    codes = ["1 ", "10", "1", "a", "2", "1.0"]
    assert sorted(codes, key=natural_code) == ["1", "1 ", "1.0", "2", "10", "a"]
    assert sorted(reversed(codes), key=natural_code) == sorted(codes, key=natural_code)
