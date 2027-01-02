"""Readers for common publisher formats, returning raw frames for `pdt.release`.

A raw frame holds, in every cell, either a value or a `pdt.data.Code` for the
publisher's own missing tokens (STANDARD.md §8). Each reader reads only the
columns asked for, since the files are often much wider than a repo's records.

    read_stata(path, columns)              Stata .dta or .dta.gz (pyreadstat, only the columns asked for);
                                           extended missing (.d, .i, .) -> Code
    read_sas(path, columns)                SAS .sas7bdat; system missing -> Code(".")
    read_csv_zip(path, member, columns)    a CSV inside a zip; empty cells stay null
    read_stata_dictionary(dat, dct, columns)   fixed-width text described by a Stata .dct;
                                           a blank numeric field is Stata's missing -> Code(".")
    read_sas_input(dat, input_sas, columns)    fixed-width text laid out by a SAS input program;
                                           `$` columns stay text (blanks too), numeric "." or blank -> Code(".")
    read_sas_xport(path, columns)          SAS transport (.xpt, also inside a zip); from pdt.xport (Task 67)
    read_sav(path, columns, rows=None)     SPSS .sav (pyreadstat); user-missing codes stay numbers,
                                           system missing -> Code(".")
"""

import io
import re
import zipfile
from pathlib import Path

import pandas as pd

from .data import Code
from .xport import read_sas_xport  # noqa: E402,F401  (re-exported; Task 67)


def _pick(available, columns, path):
    missing = [c for c in columns if c not in available]
    if missing:
        raise KeyError(f"{path}: no column(s) {missing}")
    return list(columns)


_DECOMPRESSED = {}   # (path, size, mtime) -> uncompressed temporary copy, reused across batches


def _uncompressed(path):
    """A .gz file's uncompressed copy in a temporary directory, made once per file and process
    (pyreadstat can't read compressed files); any other path as it is."""
    import atexit
    import gzip
    import shutil
    import tempfile
    path = Path(path)
    if path.suffix != ".gz":
        return path
    stat = path.stat()
    key = (str(path.resolve()), stat.st_size, stat.st_mtime)
    if key not in _DECOMPRESSED:
        tmp = Path(tempfile.mkdtemp(prefix="pdt-stata-"))
        atexit.register(shutil.rmtree, tmp, True)
        out = tmp / path.stem
        with gzip.open(path, "rb") as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst, 1 << 24)
        _DECOMPRESSED[key] = out
    return _DECOMPRESSED[key]


def _read_dta(path, **kwargs):
    """pyreadstat.read_dta, in the file's own encoding, else latin-1 (as pandas falls back)."""
    import pyreadstat
    try:
        return pyreadstat.read_dta(str(path), **kwargs)
    except UnicodeDecodeError:
        return pyreadstat.read_dta(str(path), encoding="latin1", **kwargs)


def read_stata(path, columns):
    """Stata file as a raw frame. Extended missing values (.a-.z) and system missing (.) become Codes.

    pyreadstat reads only the columns asked for, so memory follows the batch, not the file:
    300 of the GSS's 6,943 columns take 0.5 GB (pandas.read_stata parsed the whole file, 2.9 GB).
    The cells are the same as pandas.read_stata(convert_missing=True) gave: numbers in an
    integer storage type are ints, extended missing .x is Code(".x"), system missing is
    Code("."), and string variables keep their text.
    """
    plain = _uncompressed(path)
    _, meta = _read_dta(plain, metadataonly=True)
    columns = _pick(meta.column_names, columns, path)
    frame, meta = _read_dta(plain, usecols=columns, user_missing=True)
    types = meta.readstat_variable_types
    out = {}
    for name in columns:
        kind = types[name]
        numeric = kind in ("int8", "int16", "int32", "float", "double")
        integer = kind.startswith("int")
        cells = []
        for c in frame[name].tolist():
            if numeric and isinstance(c, str):
                c = Code("." + c)                      # extended missing value, e.g. "d" -> .d
            elif numeric and isinstance(c, float) and c != c:
                c = Code(".")                          # system missing
            elif integer and isinstance(c, float):
                c = int(c)                             # read as float only because of missing values
            cells.append(c)
        out[name] = pd.Series(cells, dtype=object)
    return pd.DataFrame(out)


def read_sas(path, columns, encoding="latin-1"):
    """SAS file as a raw frame; SAS's missing value (NaN once read) becomes Code(".")."""
    frame = pd.read_sas(path, format="sas7bdat", encoding=encoding)
    columns = _pick(frame.columns, columns, path)
    frame = frame[columns]
    # Built column by column: DataFrame.where() would turn Code(".") into a plain "." (Task 58,
    # found by purple on the Household Pulse Survey's INCOME).
    return pd.DataFrame({c: pd.Series([Code(".") if v != v else v for v in frame[c].tolist()], dtype=object)
                         for c in columns})


def zip_member(path, pattern):
    """The one member of a zip whose name matches pattern (a regex, case-insensitive)."""
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.search(pattern, n, re.IGNORECASE)]
    if len(names) != 1:
        raise KeyError(f"{path}: {len(names)} members match {pattern!r}: {names[:5]}")
    return names[0]


def read_csv_zip(path, member, columns, encoding="latin-1"):
    """A CSV inside a zip as a raw frame. Numbers stay numbers; empty cells are null."""
    with zipfile.ZipFile(path) as z, z.open(member) as f:
        text = io.TextIOWrapper(f, encoding=encoding)
        header = pd.read_csv(text, nrows=0).columns
    columns = _pick(header, columns, f"{path}:{member}")
    with zipfile.ZipFile(path) as z, z.open(member) as f:
        frame = pd.read_csv(io.TextIOWrapper(f, encoding=encoding), usecols=columns,
                            low_memory=False)[columns]
    return frame.astype(object).where(frame.notna(), None)


DCT_LINE = re.compile(r'_column\((\d+)\)\s+(\S+)\s+(\S+)\s+%(\d+)(?:\.\d+)?([a-z])', re.IGNORECASE)


def parse_dct(path):
    """[(name, start (0-based), width, stata type)] from a Stata dictionary's _column lines."""
    out = []
    for line in open(path, encoding="latin-1"):
        m = DCT_LINE.search(line)
        if m:
            out.append((m.group(3), int(m.group(1)) - 1, int(m.group(4)), m.group(2).lower()))
    return out


def _number(text):
    try:
        return int(text)
    except ValueError:
        return float(text)


def read_stata_dictionary(dat, dct, columns, encoding="latin-1"):
    """Fixed-width data described by a Stata .dct, as a raw frame.

    Names match case-insensitively (the NSFG's .dct writes caseid; records may write
    CASEID), and the frame uses the names asked for. Numeric fields are int or float;
    a blank numeric field is Stata's system missing, Code("."). String fields stay text.
    """
    layout = {name.lower(): (start, width, kind) for name, start, width, kind in parse_dct(dct)}
    missing = [c for c in columns if c.lower() not in layout]
    if missing:
        raise KeyError(f"{dct}: no column(s) {missing}")
    specs = [layout[c.lower()] for c in columns]
    frame = pd.read_fwf(dat, colspecs=[(start, start + width) for start, width, _ in specs],
                        names=list(columns), dtype=str, header=None, encoding=encoding,
                        keep_default_na=False, delimiter="\n")
    out = {}
    for name, (_, _, kind) in zip(columns, specs):
        cells = frame[name].tolist()
        if kind.startswith("str"):
            out[name] = pd.Series(cells, dtype=object)
        else:
            out[name] = pd.Series([Code(".") if not c.strip() else _number(c.strip()) for c in cells],
                                  dtype=object)
    return pd.DataFrame(out)


SAS_LABEL_LINE = re.compile(r'^\s*(\w+)\s*=\s*"([^"]*)"\s*$', re.MULTILINE)
SAS_LENGTH_TEXT = re.compile(r"^\s*(\w+)\s+\$\s*\d+\s*$", re.MULTILINE)
SAS_COMMENT = re.compile(r"/\*.*?\*/", re.DOTALL)
SAS_NAME = re.compile(r"^[A-Za-z_]\w*$")
SAS_RANGE = re.compile(r"^(\d+)(?:-(\d+))?$")
SAS_DECIMALS = re.compile(r"^\.(\d+)$")
# An informat: $w. or $CHARw. (text), w. or w.d (a number; d is the implied decimals).
SAS_INFORMAT = re.compile(r"^(\$(?:CHAR)?)?(\d+)\.(\d*)$", re.IGNORECASE)


def _sas_statement(text, keyword):
    """The bodies of every statement that starts with `keyword` alone on a line, each up to its ';'."""
    # A statement ends at the first ';' outside quotes: CDC's labels contain semicolons
    # ("Used birth control pills; an IUD or implant; ...").
    body = r"""((?:"[^"]*"|'[^']*'|[^;"'])*);"""
    found = re.findall(rf"^\s*{keyword}\s*$" + body, text, re.MULTILINE | re.IGNORECASE)
    return "\n".join(found)


def _sas_input_layout(path, text):
    """[(name, start (0-based), end (exclusive), is_text, implied decimals)] from an input statement.

    Reads the two styles SAS programs mix: column input (`q26 $ 281-281`, `weight 125-134`,
    with an optional `.d` of implied decimals) and formatted input (`@386 WEIGHT 10.4`,
    `@350 Q4ORIG $char8.`). A formatted column without an `@` pointer starts where the
    previous one ended, as SAS reads it. Anything else in the statement (`+n` or `#n`
    pointers, an informat it doesn't know) is an error: a column silently skipped would
    be a column missing from the data.
    """
    code = SAS_COMMENT.sub(" ", text)
    # A statement that starts with "*" is a comment, up to its ";" (BRFSS's header block,
    # NSFG's "* SAS DATA, INFILE, INPUT STATEMENTS;"). Taken as one when it starts a line.
    code = re.sub(r"^(\s*)\*[^;]*;", r"\1", code, flags=re.MULTILINE)
    m = re.search(r"^\s*input\b(.*?);", code, re.MULTILINE | re.DOTALL | re.IGNORECASE)
    if not m:
        raise ValueError(f"{path}: no input statement")
    # More than one (NSFG 1982 reads a record type, then `else input` a layout for it):
    # which columns go with which records isn't something this reader can tell.
    unquoted = re.sub(r'"[^"]*"|\'[^\']*\'', " ", code)
    if len(re.findall(r"\binput\b", unquoted, re.IGNORECASE)) > 1:
        raise ValueError(f"{path}: more than one input statement")
    # "$19-26" (BRFSS) is "$ 19-26"; ranges are split at "-" and rejoined below.
    tokens = re.sub(r"\$(\d)", r"$ \1", m.group(1)).replace("-", " - ").split()
    # Rejoin ranges split above ("281 - 281" back to "281-281").
    joined = []
    for tok in tokens:
        if joined and len(joined) >= 2 and joined[-1] == "-" and joined[-2].isdigit() and tok.isdigit():
            joined[-2:] = [f"{joined[-2]}-{tok}"]
        else:
            joined.append(tok)
    out, pointer, i, bad = [], None, 0, []
    while i < len(joined):
        tok = joined[i]
        if tok.startswith("@") and tok[1:].isdigit():
            pointer = int(tok[1:]) - 1
            i += 1
            continue
        if tok in ("@", "@@"):  # holds the line for the next input statement; no column
            i += 1
            continue
        if not SAS_NAME.match(tok):
            bad.append(tok)
            i += 1
            continue
        name, i = tok, i + 1
        dollar = i < len(joined) and joined[i] == "$"
        if dollar:
            i += 1
        spec = joined[i] if i < len(joined) else ""
        rng, fmt = SAS_RANGE.match(spec), SAS_INFORMAT.match(spec)
        if rng:
            first = int(rng.group(1))
            last = int(rng.group(2) or first)
            start, end, decimals = first - 1, last, 0
            i += 1
            if i < len(joined) and SAS_DECIMALS.match(joined[i]):
                decimals = int(SAS_DECIMALS.match(joined[i]).group(1))
                i += 1
            is_text = dollar
        elif fmt:
            if pointer is None:
                bad.append(f"{name} {spec} (no start column)")
                i += 1
                continue
            width = int(fmt.group(2))
            start, end = pointer, pointer + width
            decimals = int(fmt.group(3) or 0)
            is_text = dollar or bool(fmt.group(1))
            i += 1
        else:
            bad.append(f"{name} {spec}".strip())
            i += 1
            continue
        out.append((name, start, end, is_text, 0 if is_text else decimals))
        pointer = end
    if bad:
        raise ValueError(f"{path}: input statement has parts it can't read: {bad[:10]}")
    if not out:
        raise ValueError(f"{path}: no columns in the input statement")
    return out


def parse_sas_input(path):
    """{name: (start (0-based), end (exclusive), is_text, label or None)} from a SAS input program.

    Reads its `input` statement, in column style (`q26 $ 281-281`, `weight 125-134`) or
    formatted style (`@386 WEIGHT 10.4`, `@350 Q4ORIG $char8.`) or both, as CDC's YRBS,
    YRBSS combined and BRFSS programs write them, and fails on anything else in the
    statement. Labels come from its `label` statement. A column is text when the input
    statement marks it `$` (or a `$` informat), or when a `length` statement does
    (`CNT $3`), as the OECD's PISA 2012 program does. A label is matched by name, or
    ignoring case when that's unambiguous (PISA 2012 labels `STIDSTD` for input `StIDStd`).
    """
    text = open(path, encoding="latin-1").read()
    labels = dict(SAS_LABEL_LINE.findall(_sas_statement(text, "label")))
    by_upper = {}
    for name, label in labels.items():
        by_upper.setdefault(name.upper(), []).append(label)
    texts = {m.group(1).upper() for m in SAS_LENGTH_TEXT.finditer(_sas_statement(text, "length"))}
    out = {}
    for name, start, end, is_text, _ in _sas_input_layout(path, text):
        label = labels.get(name)
        if label is None and len(by_upper.get(name.upper(), [])) == 1:
            label = by_upper[name.upper()][0]
        out[name] = (start, end, is_text or name.upper() in texts, label)
    return out


def _sas_implied_decimals(path):
    """{name: implied decimals} for the numeric columns whose informat has them (`WEIGHT 12.7`)."""
    text = open(path, encoding="latin-1").read()
    return {name: d for name, _, _, is_text, d in _sas_input_layout(path, text) if d and not is_text}


def read_sas_input(dat, input_sas, columns, encoding="latin-1"):
    """Fixed-width text laid out by a SAS input program, as a raw frame.

    Names match exactly, as in the program. A character (`$`) column keeps its text
    exactly, blanks included: CDC's formats label " " as "Missing", so " " is a code the
    records list. A numeric column holds int or float; SAS reads "." and a blank field
    as its missing value, and both become Code("."), as in read_sas. A numeric informat
    with decimals (`WEIGHT 12.7`) applies them as SAS does: a field without a decimal
    point is divided by 10**d, and a field with one is read as written. A DOS end-of-file
    byte after the last record is dropped.
    """
    layout = parse_sas_input(input_sas)
    implied = _sas_implied_decimals(input_sas)
    missing = [c for c in columns if c not in layout]
    if missing:
        raise KeyError(f"{input_sas}: no column(s) {missing}")
    specs = [layout[c] for c in columns]
    with open(dat, encoding=encoding) as f:
        text = f.read()
    # A DOS end-of-file byte (0x1A) after the last record isn't a record (CDC's yrbs1997.dat).
    text = text.rstrip("\x1a")
    frame = pd.read_fwf(io.StringIO(text), colspecs=[(start, end) for start, end, _, _ in specs], names=list(columns),
                        dtype=str, header=None, keep_default_na=False, delimiter="\n")
    out = {}
    for name, (_, _, is_text, _) in zip(columns, specs):
        cells = frame[name].tolist()
        if is_text:
            out[name] = pd.Series(cells, dtype=object)
        else:
            d = implied.get(name, 0)
            out[name] = pd.Series([Code(".") if c.strip() in ("", ".") else _sas_number(c.strip(), d) for c in cells],
                                  dtype=object)
    return pd.DataFrame(out)


def _sas_number(field, decimals):
    """A numeric field as SAS's w.d informat reads it: implied decimals only when there's no point."""
    if decimals and "." not in field:
        return _number(field) / 10 ** decimals
    return _number(field)


def read_sav(path, columns, rows=None):
    """An SPSS .sav file's columns as a raw frame (needs pyreadstat).

    User-missing values (PISA's 95-99, an SPSS missing range) stay numbers: they're codes
    the records list as missing, with the data file as their origin when nothing else marks
    them. System missing is a token, Code("."). Whole numbers come back as int, others as
    float; string columns as text.

    rows: {column: [values]} keeps only the rows whose column holds one of the values
    (PISA's countries, `data_rows` in dataset.yaml). The column needn't be one asked for.
    """
    import pyreadstat
    rows = rows or {}
    use = list(dict.fromkeys(list(columns) + list(rows)))
    frame, meta = pyreadstat.read_sav(str(path), usecols=use, user_missing=True)
    missing = [c for c in columns if c not in frame.columns]
    if missing:
        raise KeyError(f"{path}: no column(s) {missing}")
    for col, keep in rows.items():
        frame = frame[frame[col].isin(keep)]
    frame = frame.reset_index(drop=True)
    out = {}
    for name in columns:
        if meta.readstat_variable_types.get(name) == "string":
            out[name] = pd.Series(frame[name].tolist(), dtype=object)
        else:
            out[name] = pd.Series([Code(".") if v != v else (int(v) if float(v).is_integer() else float(v))
                                   for v in frame[name].tolist()], dtype=object)
    return pd.DataFrame(out)
