"""Derived variables: values a dataset repo computes from the publisher's variables in the same
release, by a recipe that is data, not code (STANDARD.md §5.7; planning/derived_variables.md).

A derived variable's record is an ordinary variable record, kept in
`metadata/releases/<release>[/<table>]/derived_variables.jsonl`, with a `derived` block:

    "derived": {"recipe": {"op": "subtract_above", "input": "QDICMO", "threshold": 90000, "offset": 90000},
                "origin": {...}, "note": "..."}

`make data` computes it from the publisher's raw values (pdt.release) and stores it in the
release's common-format file like any column; `pdt check` recomputes it from the stored inputs.
A client never runs recipe code: it reads the stored column.

The operations, each on one row at a time. An input's missing value (a code its record lists as
missing or unresolved, a publisher token, or a blank) passes through unchanged, so the derived
variable's record lists those codes as its own missing codes.

A text input (CDC's `$` columns hold "1", not 1) is matched by its exact text: a map's keys and a
test's value are texts, spaces included (" 1" and "1 " are different keys). Only ==, !=, in and
not_in apply to text. A text cell is missing when it is blank or its text is one of the record's
missing or unresolved codes.

    copy            {"op": "copy", "input": A}
    subtract_above  {"op": "subtract_above", "input": A, "threshold": t, "offset": o[, "below": b]}
                    A - o where t <= A (< b, when given), else A (NSFG 1988 dates: 90000 + century month,
                    below the 99xxx codes)
    compare         {"op": "compare", "input": A, "test": "!=", "value": 6}
                    1 where the test holds, else 0. Tests: == != > >= < <= in not_in
    recode          {"op": "recode", "input": A, "map": {"4": 1, "5": 2, "3": 3, "6": null}}
                    A's code mapped; a code not in the map is kept; null sends a valid code to
                    missing (an empty cell, like a blank answer)
    coalesce        {"op": "coalesce", "inputs": [{"input": A}, {"input": B, "when": {"input": C,
                    "test": "==", "value": 1}}]}
                    the first input with a value that isn't missing, and whose `when` holds;
                    where none has one, the first input's own (missing) value
"""

import math
import operator

OPS = ("copy", "subtract_above", "compare", "recode", "coalesce")
TESTS = {"==": operator.eq, "!=": operator.ne, ">": operator.gt, ">=": operator.ge, "<": operator.lt,
         "<=": operator.le, "in": lambda a, b: a in b, "not_in": lambda a, b: a not in b}


class RecipeError(ValueError):
    pass


def inputs(recipe):
    """The names a recipe reads, in order."""
    op = recipe.get("op")
    if op == "coalesce":
        names = []
        for opt in recipe.get("inputs") or []:
            names.append(opt["input"])
            if opt.get("when"):
                names.append(opt["when"]["input"])
        return list(dict.fromkeys(names))
    return [recipe["input"]] if "input" in recipe else []


def problems(recipe):
    """What's wrong with a recipe's shape, as messages (empty when it's well formed)."""
    op = recipe.get("op")
    if op not in OPS:
        return [f"unknown op {op!r}; the ops are {', '.join(OPS)}"]
    out = []
    need = {"copy": ["input"], "subtract_above": ["input", "threshold", "offset"],
            "compare": ["input", "test", "value"], "recode": ["input", "map"], "coalesce": ["inputs"]}[op]
    out += [f"{op} needs {k!r}" for k in need if k not in recipe]
    if op == "compare" and recipe.get("test") not in TESTS:
        out.append(f"unknown test {recipe.get('test')!r}; the tests are {', '.join(TESTS)}")
    if op == "coalesce":
        for opt in recipe.get("inputs") or []:
            if "input" not in opt:
                out.append("each coalesce option needs 'input'")
            w = opt.get("when")
            if w and (w.get("test") not in TESTS or "input" not in w or "value" not in w):
                out.append("a 'when' needs input, test and value")
    return out


def _number(x):
    if x is None or isinstance(x, (str, bool)):
        return None
    try:
        f = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(f) else f


def _key(x):
    f = _number(x)
    if f is None:
        return str(x)
    return str(int(f)) if f.is_integer() else str(f)


def missing_codes(record):
    """The texts of a record's missing and unresolved codes."""
    return {_key(v["code"]) for v in (record or {}).get("values", []) if v.get("kind") != "valid"}


TEXT_TESTS = ("==", "!=", "in", "not_in")


def _text(x):
    """Whether a cell is text to match exactly: a string, but not a publisher token."""
    from .data import Code
    return isinstance(x, str) and not isinstance(x, Code)


def _is_missing(x, missing):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return True
    if _text(x):
        return not x.strip() or x in missing
    if _number(x) is None:            # a publisher token ('.', '.d')
        return True
    return _key(x) in missing


def _test(x, test, value):
    if _text(x):
        if test not in TEXT_TESTS:
            raise RecipeError(f"test {test!r} doesn't apply to text {x!r}; for text use {', '.join(TEXT_TESTS)}")
        return TESTS[test](x, value)
    v = value
    if test in ("in", "not_in"):
        v = [_number(y) if _number(y) is not None else y for y in value]
    elif _number(value) is not None:
        v = _number(value)
    return TESTS[test](_number(x), v)


def _out(f):
    """A whole number as int, so a derived code (1, 0) reads like the publisher's codes."""
    return int(f) if isinstance(f, float) and f.is_integer() else f


def compute(recipe, columns, records):
    """The derived values, as a list, from columns ({name: list of raw cells}, all the same length)
    and records ({name: record}, to know each input's missing codes)."""
    bad = problems(recipe)
    if bad:
        raise RecipeError("; ".join(bad))
    op = recipe["op"]
    miss = {n: missing_codes(records.get(n)) for n in inputs(recipe)}
    if op == "coalesce":
        opts = recipe["inputs"]
        n = len(columns[opts[0]["input"]])
        out = []
        for i in range(n):
            chosen = None
            for opt in opts:
                x = columns[opt["input"]][i]
                if _is_missing(x, miss[opt["input"]]):
                    continue
                w = opt.get("when")
                if w:
                    y = columns[w["input"]][i]
                    if _is_missing(y, miss[w["input"]]) or not _test(y, w["test"], w["value"]):
                        continue
                chosen = x if _text(x) else _out(_number(x))
                break
            out.append(chosen if chosen is not None else columns[opts[0]["input"]][i])
        return out
    src, m = columns[recipe["input"]], miss[recipe["input"]]
    out = []
    for x in src:
        if _is_missing(x, m):
            out.append(x)
            continue
        f = _number(x)
        if op == "copy":
            out.append(x)
        elif _text(x) and op == "recode":
            out.append(recipe["map"].get(x, x))
        elif _text(x) and op == "compare":
            out.append(1 if _test(x, recipe["test"], recipe["value"]) else 0)
        elif _text(x):
            raise RecipeError(f"{op} doesn't apply to text {x!r}")
        elif op == "subtract_above":
            hit = f >= recipe["threshold"] and ("below" not in recipe or f < recipe["below"])
            out.append(_out(f - recipe["offset"] if hit else f))
        elif op == "compare":
            out.append(1 if _test(f, recipe["test"], recipe["value"]) else 0)
        elif op == "recode":
            out.append(recipe["map"].get(_key(x), _out(f)))
    return out


def order(records):
    """Derived records in an order where each comes after the derived variables it reads; raises
    RecipeError on a cycle."""
    derived = {r["name"]: r for r in records if r.get("derived")}
    done, out = set(), []

    def visit(name, path):
        if name in done:
            return
        if name in path:
            raise RecipeError(f"derived variables read each other in a cycle: {' -> '.join(path + [name])}")
        for dep in inputs(derived[name]["derived"]["recipe"]):
            if dep in derived:
                visit(dep, path + [name])
        done.add(name)
        out.append(derived[name])
    for name in derived:
        visit(name, [])
    return out


def add_derived(raw, records, only=None):
    """raw (a frame of the publisher's columns) with the derived columns added (all, or those in
    `only` and what they read), computed in dependency order. records: {name: record}."""
    import pandas as pd
    need = None
    if only is not None:
        need, stack = set(), list(only)
        while stack:
            n = stack.pop()
            if n in need or not records.get(n, {}).get("derived"):
                continue
            need.add(n)
            stack += inputs(records[n]["derived"]["recipe"])
    for rec in order(records.values()):
        if need is not None and rec["name"] not in need:
            continue
        cols = {n: raw[n].tolist() for n in inputs(rec["derived"]["recipe"])}
        raw[rec["name"]] = pd.Series(compute(rec["derived"]["recipe"], cols, records), index=raw.index,
                                     dtype=object)
    return raw


def base_inputs(names, records):
    """The publisher's columns needed to compute names (derived ones expanded through their inputs)."""
    out, seen = [], set()

    def walk(n):
        if n in seen:
            return
        seen.add(n)
        rec = records.get(n)
        if rec and rec.get("derived"):
            for dep in inputs(rec["derived"]["recipe"]):
                walk(dep)
        else:
            out.append(n)
    for n in names:
        walk(n)
    return out


def describe(recipe):
    """A recipe in plain words, for the site and load's report."""
    op = recipe.get("op")
    if op == "copy":
        return f"{recipe['input']}, as it is"
    if op == "subtract_above":
        span = f"{recipe['threshold']:,} or more" + (f" and below {recipe['below']:,}" if "below" in recipe else "")
        return f"{recipe['input']}, less {recipe['offset']:,} where it is {span}"
    if op == "compare":
        words = {"==": "is", "!=": "isn't", ">": "is more than", ">=": "is at least", "<": "is less than",
                 "<=": "is at most", "in": "is one of", "not_in": "isn't one of"}[recipe["test"]]
        return f"1 where {recipe['input']} {words} {recipe['value']}, else 0"
    if op == "recode":
        shown = lambda k: f'"{k}"' if k != k.strip() else k              # " 1" and "1" differ
        pairs = ", ".join(f"{shown(k)}→{'missing' if v is None else v}" for k, v in recipe["map"].items())
        return f"{recipe['input']} with its codes mapped: {pairs}"
    if op == "coalesce":
        parts = []
        for i, opt in enumerate(recipe["inputs"]):
            w = opt.get("when")
            parts.append(("" if i == 0 else "else ") + opt["input"] + " where it has a value"
                         + (f" and {w['input']} {w['test']} {w['value']}" if w else ""))
        return "; ".join(parts)
    return str(recipe)
