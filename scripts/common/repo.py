# -*- coding: utf-8 -*-
"""Shared plumbing for the download and build scripts: repository paths, config files,
credentials, a polite HTTP client, atomic writes and a JSON manifest.

Used by the scripts in scripts/sources/ (and later scripts/databases/, scripts/warehouse/).
A script imports it by finding the scripts/ folder above itself:

    for _p in Path(__file__).resolve().parents:          # find scripts/ (it holds common/)
        if (_p / "common" / "repo.py").exists():
            sys.path.insert(0, str(_p))
            break
    from common.repo import ...

The repository root is found the same way (the folder holding config/local_config.yml), so
scripts work at any folder depth.
"""
import csv
import datetime as dt
import hashlib
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml
from dotenv import load_dotenv

REPO_DIR = next(p for p in Path(__file__).resolve().parents
                if (p / "config" / "local_config.yml").exists())   # .../DATA-REPOSITORY

# Credentials: the nearest .env at or above the repository (D:/Project/.env, one level up),
# found from the repository's location, not the current folder.
_env = next((p / ".env" for p in (REPO_DIR, *REPO_DIR.parents) if (p / ".env").is_file()), None)
if _env:
    load_dotenv(_env)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------------------
# Paths and config
# ---------------------------------------------------------------------------
def load_yaml(name):
    """config/<name> as a dict (empty dict if the file is empty)."""
    with open(REPO_DIR / "config" / name, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def shared_config():
    return load_yaml("local_config.yml")


def _anchor(p):
    p = Path(p)
    return (p if p.is_absolute() else REPO_DIR / p).resolve()


def output_root(folder, create=True):
    """Output_Folder/<folder> (e.g. "3_FRED")."""
    d = _anchor(shared_config()["output_path"]) / folder
    if create:
        d.mkdir(parents=True, exist_ok=True)
    return d


def input_root(folder):
    """Input_Folder/<folder>: data we keep and never regenerate."""
    return _anchor(shared_config().get("input_path", "Input_Folder/")) / folder


def config_path(name):
    return REPO_DIR / "config" / name


def env(name, required=True, hint=""):
    v = os.environ.get(name, "").strip()
    if required and not v:
        sys.exit(f"Set {name} in the .env one directory above the repository. {hint}".strip())
    return v


def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")


# ---------------------------------------------------------------------------
# Files
# ---------------------------------------------------------------------------
def atomic_write(path, data):
    """Write bytes (or str) to path via a .tmp file, so a crash never leaves half a file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)
    os.replace(tmp, path)


class Manifest:
    """{key: entry} kept in a JSON file, saved after every change."""

    def __init__(self, path):
        self.path = Path(path)
        self.data = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {}

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, entry):
        self.data[key] = entry
        atomic_write(self.path, json.dumps(self.data, indent=1, sort_keys=True))


def append_log(path, header, row):
    """Append one row to a CSV log, writing the header the first time."""
    path = Path(path)
    new = not path.exists()
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(header)
        w.writerow(row)


def read_list(path):
    """A series/market list CSV from config/ as a list of dicts (blank lines and rows whose
    first value starts with # are skipped)."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    first = list(rows[0].keys())[0] if rows else None
    return [r for r in rows if first and (r[first] or "").strip()
            and not r[first].strip().startswith("#")]


def save_versioned(path, data, manifest, key, fingerprint=None, meta=None):
    """Write `data` to `path` unless the manifest shows the same content (fingerprint).
    The previous version, if any, is moved to <folder>/_archive/<date it was saved>/.
    Returns "new", "updated" or "unchanged"."""
    path = Path(path)
    fp = fingerprint or hashlib.sha256(data).hexdigest()
    held = manifest.get(key) or {}
    if path.exists() and held.get("fingerprint") == fp:
        manifest.set(key, dict(held, checked_at=now_iso()))
        return "unchanged"
    status = "new"
    if path.exists():
        saved = (held.get("saved_at") or now_iso())[:10]
        arch = path.parent / "_archive" / saved / path.name
        arch.parent.mkdir(parents=True, exist_ok=True)
        os.replace(path, arch)
        status = "updated"
    atomic_write(path, data)
    manifest.set(key, dict(meta or {}, fingerprint=fp, bytes=len(data),
                           saved_at=now_iso(), checked_at=now_iso()))
    return status


_HTML_NOISE = re.compile(rb"<script.*?</script>|<style.*?</style>|<!--.*?-->", re.S | re.I)
_HTML_TAG = re.compile(rb"<[^>]+>")
_SPACE = re.compile(rb"\s+")


def doc_fingerprint(data):
    """Content hash of a document. For a web page only the visible text counts: scripts,
    styles, tags and their attributes (session tokens, CDN email obfuscation, tracking ids)
    change on every visit, so a page is archived only when what it says changes."""
    head = data[:500].lstrip().lower()
    if head.startswith((b"<!doctype", b"<html")) or b"<html" in head:
        data = _SPACE.sub(b" ", _HTML_TAG.sub(b" ", _HTML_NOISE.sub(b" ", data))).strip()
    return hashlib.sha256(data).hexdigest()


def fetch_docs(http, docs_dir, docs, manifest, secrets=()):
    """Download the source's own documentation into `docs_dir` (raw/_docs/), as delivered.

    `docs` is a list of {"name", "url", "file"}. A file is rewritten only when its content
    changed; the previous version goes to _docs/_archive/<date>/. Any secret (API key) is
    blanked out of the saved bytes and the recorded URL. Returns the names that failed."""
    docs_dir = Path(docs_dir)
    counts, failed = {}, []
    for d in docs:
        try:
            data = http.get(d["url"], timeout=300)
            for s in secrets:
                if s:
                    data = data.replace(s.encode(), b"***")
            status = save_versioned(docs_dir / d["file"], data, manifest, f"_docs/{d['file']}",
                                    doc_fingerprint(data),
                                    {"name": d["name"], "url": redact(d["url"])})
        except Exception as e:
            print(f"[FAIL] docs {d['name']}: {type(e).__name__}: {redact(e)}")
            failed.append(d["name"])
            continue
        counts[status] = counts.get(status, 0) + 1
        if status != "unchanged":
            print(f"[docs {status}] {d['name']} -> _docs/{d['file']}")
    if docs:
        print(f"[docs] {len(docs)} document(s): "
              + ", ".join(f"{v} {k}" for k, v in sorted(counts.items()))
              + (f"; failed: {failed}" if failed else ""))
    return failed


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
_SECRET_RE = re.compile(r"(api_key|key|token)=[^&\s]+", re.I)


def redact(text):
    """Remove API keys from a URL or message before printing or logging it."""
    return _SECRET_RE.sub(r"\1=***", str(text))


class Http:
    """One rate limit shared by all threads, an identifying User-Agent, and retries with
    backoff on 429 / 5xx / network errors (Retry-After is honoured). 404 raises at once."""

    RETRY_CODES = (403, 429, 500, 502, 503, 504)

    def __init__(self, requests_per_second=2.0, retry_waits=(10, 30, 60, 120),
                 user_agent="DATA-REPOSITORY research downloader", retry_403=False):
        self.min_gap = 1.0 / float(requests_per_second)
        self.waits = list(retry_waits)
        self.ua = user_agent
        self.retry_403 = retry_403
        self._lock = threading.Lock()
        self._last = 0.0

    def _throttle(self):
        with self._lock:
            wait = self._last + self.min_gap - time.time()
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()

    def open(self, url, params=None, method="GET", timeout=120):
        if params:
            url = url + ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
        for attempt in range(len(self.waits) + 1):
            self._throttle()
            req = urllib.request.Request(url, method=method, headers={"User-Agent": self.ua})
            try:
                return urllib.request.urlopen(req, timeout=timeout)
            except urllib.error.HTTPError as e:
                retry = e.code in self.RETRY_CODES and (e.code != 403 or self.retry_403)
                if not retry or attempt == len(self.waits):
                    raise urllib.error.HTTPError(redact(url), e.code, e.reason, e.headers, None) from None
                wait = self.waits[attempt]
                ra = e.headers.get("Retry-After") if e.headers else None
                if ra and ra.isdigit():
                    wait = max(wait, int(ra))
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as e:
                if attempt == len(self.waits):
                    raise ConnectionError(f"{redact(url)}: {redact(e)}") from None
                wait = self.waits[attempt]
            print(f"   [retry] waiting {wait}s: {redact(url)[:120]}", flush=True)
            time.sleep(wait)

    def get(self, url, params=None, timeout=120):
        with self.open(url, params, timeout=timeout) as r:
            return r.read()

    def get_json(self, url, params=None, timeout=120):
        return json.loads(self.get(url, params, timeout))

    def head(self, url, timeout=60):
        """{'last_modified', 'size'} from a HEAD request."""
        with self.open(url, method="HEAD", timeout=timeout) as r:
            return {"last_modified": r.headers.get("Last-Modified"),
                    "size": int(r.headers.get("Content-Length") or 0) or None}

    def download(self, url, dest, timeout=600):
        """Stream url to dest via a .part file; returns bytes written."""
        dest = Path(dest)
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        got = 0
        with self.open(url, timeout=timeout) as r, open(tmp, "wb") as f:
            while True:
                block = r.read(4 * 1024 * 1024)
                if not block:
                    break
                f.write(block)
                got += len(block)
        os.replace(tmp, dest)
        return got
