"""A dataset repo's published data release, fetched and cached for `load` (Task 85, step 5).

A data release is a GitHub release of the dataset repo, tagged `data-YYYY-MM-DD`, whose assets are
the files `pdt package` assembles: the common-format files, the publisher's data files, SHA256SUMS
and manifest.json. The tag is on the commit whose records built the files, so the repo at that tag
is the metadata that goes with them.

    root = fetch_repo("AllenDowney", "pdt-nsfg", "data-2026-11-30")   # the repo at the tag, cached
    manifest = fetch_manifest(...)                                     # files, hashes, versions
    fetch_files(root, owner, repo, tag, manifest, ["nsfg-1982-female.parquet"])

Files are cached under $PDT_CACHE (default ~/.cache/pdt)/<owner>/<repo>/<tag>/, downloaded once, and
checked against the manifest's SHA-256 on every load. A cached file that doesn't match is
downloaded again; a download that doesn't match is an error.
"""

import hashlib
import io
import json
import os
import re
import shutil
import tarfile
import urllib.request
from pathlib import Path

SPEC = re.compile(r"^([A-Za-z0-9][A-Za-z0-9-]*)/([A-Za-z0-9._-]+)$")
TAG = re.compile(r"^data-\d{4}-\d{2}-\d{2}(\.\d+)?$")


class RemoteError(Exception):
    pass


def parse_spec(spec):
    """(owner, repo) for "owner/repo" that isn't a local path, else None."""
    m = SPEC.match(str(spec))
    # a local dataset repo of that name wins; a folder that only looks like it (a cache under the
    # working directory, <owner>/<repo>/<version>/) doesn't
    if not m or (Path(spec) / "dataset.yaml").exists():
        return None
    return m.group(1), m.group(2)


def cache_root():
    """$PDT_CACHE, else $XDG_CACHE_HOME/pdt, else ~/.cache/pdt."""
    if os.environ.get("PDT_CACHE"):
        return Path(os.environ["PDT_CACHE"])
    if os.environ.get("XDG_CACHE_HOME"):
        return Path(os.environ["XDG_CACHE_HOME"]) / "pdt"
    return Path.home() / ".cache" / "pdt"


def _get(url, tries=3):
    """The bytes at a URL, retried: GitHub's asset URLs redirect to signed URLs that can expire
    between the redirect and the download (HTTP 618, "jwt:expired"), and a new request gets a new
    one. Tests replace this."""
    import time
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "publicdatatoolkit"})
            with urllib.request.urlopen(req, timeout=120) as resp:
                return resp.read()
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(2 * (attempt + 1))


def latest_tag(owner, repo):
    """The newest data-YYYY-MM-DD release of the repo."""
    try:
        releases = json.loads(_get(f"https://api.github.com/repos/{owner}/{repo}/releases?per_page=100"))
    except Exception as e:
        raise RemoteError(f"can't list {owner}/{repo}'s releases: {e}") from None
    tags = sorted(r["tag_name"] for r in releases if TAG.match(r.get("tag_name", "")) and not r.get("draft"))
    if not tags:
        raise RemoteError(f"{owner}/{repo} has no data release (a release tagged data-YYYY-MM-DD)")
    return tags[-1]


def _dir(owner, repo, tag):
    return cache_root() / owner / repo / tag


def fetch_repo(owner, repo, tag):
    """The repo's files at the tag (its metadata), downloaded once into the cache."""
    out = _dir(owner, repo, tag) / "repo"
    if (out / "dataset.yaml").exists():
        return out
    try:
        blob = _get(f"https://codeload.github.com/{owner}/{repo}/tar.gz/refs/tags/{tag}")
    except Exception as e:
        raise RemoteError(f"can't fetch {owner}/{repo} at {tag}: {e}") from None
    tmp = out.with_name("repo.tmp")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tar:
        for member in tar.getmembers():
            parts = Path(member.name).parts[1:]          # drop the top directory (<repo>-<tag>/)
            if not parts or ".." in parts or member.issym() or member.islnk():
                continue
            if parts[0] in ("docs", "agent", "export", "data"):
                continue                                 # views and data aren't needed to load
            target = tmp.joinpath(*parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(tar.extractfile(member).read())
    shutil.rmtree(out, ignore_errors=True)
    tmp.rename(out)
    return out


def fetch_manifest(owner, repo, tag):
    path = _dir(owner, repo, tag) / "manifest.json"
    if not path.exists():
        try:
            blob = _get(f"https://github.com/{owner}/{repo}/releases/download/{tag}/manifest.json")
        except Exception as e:
            raise RemoteError(f"{owner}/{repo} {tag} has no manifest.json: {e}") from None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    return json.loads(path.read_text())


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch_files(root, owner, repo, tag, manifest, names):
    """Put the named common-format files in root/data/processed, from the cache or the release,
    each checked against the manifest. Returns their paths."""
    by_name = {f["name"]: f for f in manifest.get("files", [])}
    processed = Path(root) / "data" / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    out = []
    for name in names:
        entry = by_name.get(name)
        if entry is None:
            raise RemoteError(f"{owner}/{repo} {tag}'s data release has no {name}")
        path = processed / name
        if not path.exists() or sha256(path) != entry["sha256"]:
            try:
                blob = _get(f"https://github.com/{owner}/{repo}/releases/download/{tag}/{name}")
            except Exception as e:
                raise RemoteError(f"can't download {name} from {owner}/{repo} {tag}: {e}") from None
            if hashlib.sha256(blob).hexdigest() != entry["sha256"]:
                raise RemoteError(f"{name} from {owner}/{repo} {tag} doesn't match its manifest's SHA-256")
            path.write_bytes(blob)
        out.append(path)
    return out
