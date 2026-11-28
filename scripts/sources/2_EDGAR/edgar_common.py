# -*- coding: utf-8 -*-
"""Shared plumbing for the 2_EDGAR scripts: paths, config, the SEC contact header,
a rate limiter shared by all threads, and HTTP requests with retries.

SEC's fair-access rules: identify yourself with a User-Agent that has a name and an
email, and stay under 10 requests per second. Both are enforced here, so no script can
forget them.
"""
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import yaml
from dotenv import find_dotenv, load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent          # .../scripts/sources/2_EDGAR
REPO_DIR = next(p for p in Path(__file__).resolve().parents
                if (p / "config" / "local_config.yml").exists())   # .../DATA-REPOSITORY

load_dotenv(find_dotenv() or find_dotenv(usecwd=True))  # nearest .env upward (D:/Project/.env)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def load_config():
    """(shared config, EDGAR config) from config/local_config.yml and config/2_EDGAR_config.yml."""
    with open(REPO_DIR / "config" / "local_config.yml", "r") as f:
        shared = yaml.safe_load(f)
    with open(REPO_DIR / "config" / "2_EDGAR_config.yml", "r") as f:
        edgar = yaml.safe_load(f)
    return shared, edgar


def output_dirs(shared, edgar):
    """Output_Folder/2_EDGAR and its raw/bulk, raw/filings and meta folders (created)."""
    out = Path(shared["output_path"])
    root = (out if out.is_absolute() else REPO_DIR / out).resolve() / edgar["settings"]["output_folder"]
    dirs = {"root": root, "bulk": root / "raw" / "bulk", "filings": root / "raw" / "filings",
            "meta": root / "meta"}
    for d in dirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return dirs


def user_agent(edgar):
    name = edgar["settings"].get("user_agent_env", "SEC_USER_AGENT")
    ua = os.environ.get(name, "").strip()
    if not ua or "@" not in ua:
        sys.exit(f"Set {name} in the .env one directory above the repository, e.g.\n"
                 f"  {name}=Your Name your.email@example.com\n"
                 "SEC blocks automated requests that do not identify a contact.")
    return ua


import re as _re

_TYPE_RE = _re.compile(rb"([A-Z0-9][A-Z0-9\-/\.]{1,15})\s+\d+\s+\S+\.(?:htm|html|txt|paper)")


def primary_doc_problem(data, filename=""):
    """Why a downloaded *primary document* does not look like the report itself, or ''.

    SEC's metadata occasionally names an exhibit (EX-21, EX-23, ...) or an empty/binary file
    as a filing's primary document; the report text is then in another document of the
    filing, so the full submission text should be fetched as well. Paper-filing
    placeholders (*.paper) are genuine and not flagged."""
    if filename.endswith(".paper"):
        return ""
    if len(data) < 1024:
        return f"tiny ({len(data)} bytes)"
    head = _re.sub(rb"<[^>]+>", b" ", data[:3000])
    m = _TYPE_RE.search(head[:1500])
    if m and m.group(1).startswith(b"EX-"):
        return f"primary document is an exhibit ({m.group(1).decode('ascii', 'replace')})"
    return ""


class SEC:
    """HTTP client for sec.gov: one shared rate limit, contact header, retries with backoff."""

    def __init__(self, edgar):
        s = edgar["settings"]
        self.ua = user_agent(edgar)
        self.min_gap = 1.0 / float(s.get("max_requests_per_second", 8))
        self.waits = list(s.get("retry_waits", [10, 30, 60, 120]))
        self._lock = threading.Lock()
        self._last = 0.0

    def _throttle(self):
        with self._lock:
            wait = self._last + self.min_gap - time.time()
            if wait > 0:
                time.sleep(wait)
            self._last = time.time()

    def open(self, url, method="GET", timeout=120):
        """Open a URL (caller reads/closes). 404 raises at once; 429, 5xx and network
        errors are retried with the configured waits (Retry-After is honoured)."""
        for attempt in range(len(self.waits) + 1):
            self._throttle()
            req = urllib.request.Request(url, method=method,
                                         headers={"User-Agent": self.ua, "Accept-Encoding": "identity"})
            try:
                return urllib.request.urlopen(req, timeout=timeout)
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429, 500, 502, 503, 504) or attempt == len(self.waits):
                    raise
                wait = self.waits[attempt]
                retry_after = e.headers.get("Retry-After") if e.headers else None
                if retry_after and retry_after.isdigit():
                    wait = max(wait, int(retry_after))
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                if attempt == len(self.waits):
                    raise
                wait = self.waits[attempt]
            time.sleep(wait)

    def get(self, url, timeout=120):
        with self.open(url, timeout=timeout) as r:
            return r.read()
