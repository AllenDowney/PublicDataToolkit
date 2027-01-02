"""pdt.readers.read_sas_input on formatted input (`@n NAME w.d`), as CDC's single-year YRBS programs write it."""

import glob
import os
import re

import pytest

from pdt import data, readers

# Mixed styles, as in CDC's 2005 program: column ranges, then `@` pointers with informats,
# an informat without a pointer (it starts where the last column ended), $char, and a
# label with semicolons in it.
PROGRAM = """\
/* Run the formats program first; then this one. */
filename datain 'c:\\yrbs\\data.dat';
data yrbs;
infile datain lrecl=40;
input
Q1 $ 1-1
Q2 $ 2-3
@4 Q5 4.2
@8 RACEORIG $char3.
@11 WEIGHT 8.4
PSU 3.
@22 QN8 1.
;
label
Q1="How old are you"
Q2="What grade; if any"
Q5="Height in meters"
RACEORIG="Race, as asked"
WEIGHT="Analysis weight"
PSU="Primary sampling unit"
QN8="Rarely or never wore a seat belt"
;
run;
"""

# Columns:   Q1 Q2 Q5   RACEORIG WEIGHT    PSU QN8
ROWS = [
    "1" + "09" + "1.73" + "A B" + "00015000" + "101" + "1",
    "2" + " 1" + "0165" + "   " + "0.987654" + "102" + " ",
    " " + "12" + "    " + "C  " + "        " + "  ." + ".",
]


@pytest.fixture
def files(tmp_path):
    sas, dat = tmp_path / "input.sas", tmp_path / "data.dat"
    sas.write_text(PROGRAM)
    dat.write_text("\r\n".join(ROWS) + "\r\n")
    return dat, sas


def test_layout_of_mixed_styles(files):
    _, sas = files
    layout = readers.parse_sas_input(sas)
    assert list(layout) == ["Q1", "Q2", "Q5", "RACEORIG", "WEIGHT", "PSU", "QN8"]
    assert layout["Q2"] == (1, 3, True, "What grade; if any")        # a semicolon in a label
    assert layout["Q5"] == (3, 7, False, "Height in meters")
    assert layout["RACEORIG"] == (7, 10, True, "Race, as asked")       # $char is text
    assert layout["WEIGHT"] == (10, 18, False, "Analysis weight")
    assert layout["PSU"] == (18, 21, False, "Primary sampling unit")   # no pointer: after WEIGHT
    assert layout["QN8"] == (21, 22, False, "Rarely or never wore a seat belt")


def test_implied_decimals_only_without_a_point(files):
    dat, sas = files
    raw = readers.read_sas_input(dat, sas, ["Q5", "WEIGHT", "PSU"])
    assert raw["Q5"].tolist()[:2] == [1.73, 1.65]                       # "1.73" as written; "0165" / 100
    assert raw["WEIGHT"].tolist()[:2] == [1.5, 0.987654]                # "00015000" / 10**4; as written
    assert raw["PSU"].tolist()[:2] == [101, 102]
    last = [raw[c].iloc[2] for c in ["Q5", "WEIGHT", "PSU"]]
    assert all(isinstance(c, data.Code) and c == "." for c in last)    # blank and "." are missing


def test_text_columns_kept_exactly(files):
    dat, sas = files
    raw = readers.read_sas_input(dat, sas, ["Q1", "Q2", "RACEORIG"])
    assert raw["Q1"].tolist() == ["1", "2", " "]
    assert raw["Q2"].tolist() == ["09", " 1", "12"]
    assert raw["RACEORIG"].tolist() == ["A B", "   ", "C  "]


def test_dos_end_of_file_byte_is_not_a_record(files, tmp_path):
    dat, sas = files
    eof = tmp_path / "eof.dat"
    eof.write_bytes(dat.read_bytes() + b"\x1a")                          # CDC's yrbs1997.dat
    plain = readers.read_sas_input(dat, sas, ["Q1", "Q2", "RACEORIG"])
    raw = readers.read_sas_input(eof, sas, ["Q1", "Q2", "RACEORIG"])
    assert raw.equals(plain)


def test_fails_on_what_it_cannot_read(tmp_path):
    for body, part in [("@1 Q1 $1. +2 Q2 $1.", "+2"),          # a relative pointer
                       ("@1 Q1 $1. Q2 MMDDYY8.", "MMDDYY8."),   # an informat it doesn't know
                       ("Q1 $1.", "no start column")]:          # an informat with no start
        sas = tmp_path / "bad.sas"
        sas.write_text(f"data x;\ninput\n{body}\n;\nrun;\n")
        with pytest.raises(ValueError, match=re.escape(part)):
            readers.parse_sas_input(sas)


def test_no_input_statement(tmp_path):
    sas = tmp_path / "none.sas"
    sas.write_text("data x;\nset y;\nrun;\n")
    with pytest.raises(ValueError, match="no input statement"):
        readers.parse_sas_input(sas)


# CDC's own programs, when a folder of them is at hand (they aren't in this repo):
# PDT_SAS_PROGRAMS=/path/to/folder pytest lib/tests/test_readers_sas_formatted.py
CDC = os.environ.get("PDT_SAS_PROGRAMS")


@pytest.mark.skipif(not CDC, reason="set PDT_SAS_PROGRAMS to a folder of SAS input programs")
def test_cdc_programs_parse_whole():
    paths = sorted(glob.glob(os.path.join(CDC, "*.sas")))
    assert paths
    for path in paths:
        layout = readers.parse_sas_input(path)
        spans = sorted((start, end) for start, end, _, _ in layout.values())
        assert all(b[0] >= a[1] for a, b in zip(spans, spans[1:])), f"{path}: columns overlap"
        design = {name.upper() for name in layout} & {"WEIGHT", "PSU", "STRATUM"}
        assert design == {"WEIGHT", "PSU", "STRATUM"}, f"{path}: design variables {design}"
        assert all(label for *_, label in layout.values()), f"{path}: a column without a label"


def test_brfss_dollar_before_the_range(tmp_path):
    sas = tmp_path / "brfss.sas"
    sas.write_text("data x;\nINPUT\nIDATE $19-26\nIMONTH $19-20\n_STATE 1-2\n;\nrun;\n")
    layout = readers.parse_sas_input(sas)
    assert layout["IDATE"][:3] == (18, 26, True)
    assert layout["_STATE"][:3] == (0, 2, False)


def test_more_than_one_input_statement(tmp_path):
    sas = tmp_path / "two.sas"
    sas.write_text("data x;\ninput rec_type 1-2 @;\nif rec_type=0 then delete;\nelse input\nA 3-4\n;\nrun;\n")
    with pytest.raises(ValueError, match="more than one input statement"):
        readers.parse_sas_input(sas)


def test_comment_statements_are_not_input(tmp_path):
    sas = tmp_path / "comments.sas"
    sas.write_text("* INPUT      DATAIN   FILEREF OF ASCII DATAFILE ;\n/* the input statement */\n"
                   "* SAS DATA, INFILE, INPUT STATEMENTS;\ndata x;\nINPUT\nA 1-2\n;\nrun;\n")
    assert list(readers.parse_sas_input(sas)) == ["A"]
