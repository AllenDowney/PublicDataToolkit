"""Make the site fixtures for the snapshot tests (Task 82, planning/v03_refactor.md, Part 3).

Copies the metadata of six dataset repos into lib/tests/fixtures/sites/<repo>/: dataset.yaml,
sources.yaml and metadata/ (no data, no views). Five are copied whole. pdt-gss is trimmed to the
variables in GSS_KEEP, with the links, groups, corrections, code lists and derived properties that
refer only to them; its lineages.jsonl is left out, so the site names its pages by rule.

The fixtures are copies on purpose: the tests check the generator, not the live records. Run this
again when a site's records change shape, then review the snapshot diffs (pytest --update-snapshots).

    python lib/tests/fixtures/make_site_fixtures.py [--source ~]
"""

import argparse
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITES = ["pdt-nsfg", "pdt-gss", "pdt-cps-asec", "pdt-nlsy97", "pdt-fars", "pdt-ces"]

# GSS: key and design, common answers, corrections (racopen ...), two batteries, a rename
# (strvbiasy -> strvbias), data_revised (dwellpre), a cumulative variable built from yearly items
# (vote_ts <- vote68 ...), and a shared code list (industry).
GSS_KEEP = {
    "year", "id", "ballot", "wtssps", "wtssnrps", "wtssall", "wtss", "wtssnr", "vstrat", "vpsu",
    "sex", "age", "abany", "abdefect", "natfare", "racopen", "racschol", "racfew", "rachaf",
    "abcon1", "abcon2", "abcon3", "agape1", "agape2", "agape3", "agape4",
    "strvbiasy", "strvbias", "dwellpre", "industry",
    "vote_ts", "vote68", "vote72", "vote76", "vote80", "vote84", "vote88", "vote92",
}


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()] if path.exists() else []


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def copy_whole(src, dst):
    for name in ("dataset.yaml", "sources.yaml"):
        shutil.copy2(src / name, dst / name)
    shutil.copytree(src / "metadata", dst / "metadata")


def trim_gss(src, dst, keep):
    for name in ("dataset.yaml", "sources.yaml"):
        shutil.copy2(src / name, dst / name)
    meta, out = src / "metadata", dst / "metadata"
    lists = set()
    for path in sorted((meta / "releases").glob("*/variables.jsonl")):
        recs = [r for r in read_jsonl(path) if r["name"] in keep]
        lists |= {r["code_list"] for r in recs if r.get("code_list")}
        write_jsonl(out / path.relative_to(meta), recs)
    write_jsonl(out / "links.jsonl", [k for k in read_jsonl(meta / "links.jsonl")
                                      if k["from"]["name"] in keep and k["to"]["name"] in keep])
    groups = []
    for g in read_jsonl(meta / "groups.jsonl"):
        members = [m for m in g.get("members", []) if m["name"] in keep]
        if members:
            groups.append({**g, "members": members})
    write_jsonl(out / "groups.jsonl", groups)
    write_jsonl(out / "corrections.jsonl", [c for c in read_jsonl(meta / "corrections.jsonl")
                                            if c["target"].get("name") in keep])
    write_jsonl(out / "code_lists.jsonl", [c for c in read_jsonl(meta / "code_lists.jsonl") if c["id"] in lists])
    for path in sorted((meta / "derived").glob("*.jsonl")):
        write_jsonl(out / "derived" / path.name, [d for d in read_jsonl(path)
                                                  if d["target"].get("variable") in keep])
    (out / "annotations").mkdir(parents=True, exist_ok=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--source", default=str(Path.home()), help="the folder that holds the pdt-* repos")
    args = p.parse_args(argv)
    for repo in SITES:
        src, dst = Path(args.source) / repo, HERE / "sites" / repo
        if dst.exists():
            shutil.rmtree(dst)
        dst.mkdir(parents=True)
        if repo == "pdt-gss":
            trim_gss(src, dst, GSS_KEEP)
        else:
            copy_whole(src, dst)
        size = sum(f.stat().st_size for f in dst.rglob("*") if f.is_file())
        print(f"{repo}: {size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
