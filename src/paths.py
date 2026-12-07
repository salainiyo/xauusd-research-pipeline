"""Single source of truth for every filesystem location (AGENTS.md section 6).

Resolves all paths relative to the repository root so scripts can be launched
from any working directory.
"""

from __future__ import annotations

import hashlib
import os
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
STANDALONE = ROOT / "standalone"
DATA = ROOT / "data"
CACHE = DATA / "cache"
RESULTS = ROOT / "results"
RUNS = RESULTS / "runs"
LOGS = ROOT / "logs"
DOCS = ROOT / "docs"
TESTS = ROOT / "tests"
BOOKS = ROOT / "books"
KB = CACHE / "vector_db"
CONFIG = ROOT / "config"
FIRMS = CONFIG / "firms"
SCRIPTS = ROOT / "scripts"
RESEARCH = ROOT / "research"
EVIDENCE = RESEARCH / "evidence"
BRIEFS = RESEARCH / "briefs"
CAMPAIGNS = RESEARCH / "campaigns"

DATASETS = ROOT / "datasets"

# Prefer the owner-provided datasets/ folder; fall back to data/ (section 2).
def _resolve(primary: Path, fallback: Path) -> Path:
    return primary if primary.exists() else fallback


H1_CSV = _resolve(DATASETS / "xauusd_h1_2016-2026.csv", DATA / "XAU_H1.csv")
M15_CSV = _resolve(DATASETS / "XAU_M15.csv", DATA / "XAU_M15.csv")

NUMBA_CACHE_DIR = CACHE / "numba"


def ensure_dirs() -> None:
    for d in (DATA, DATASETS, CACHE, NUMBA_CACHE_DIR, RESULTS, RUNS, LOGS,
              DOCS, BOOKS, KB, FIRMS, SCRIPTS, RESEARCH, EVIDENCE, BRIEFS,
              CAMPAIGNS):
        d.mkdir(parents=True, exist_ok=True)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def new_run_dir(sweep: str) -> Path:
    """Create and return a unique run-id folder: results/runs/<UTC ts>_<sweep>/.

    Refuses to overwrite (section 6: a run writing outside its own folder, or
    overwriting an existing folder, is a bug).
    """
    RUNS.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = RUNS / f"{ts}_{sweep}"
    if run_dir.exists():
        raise RuntimeError(f"run-id collision: {run_dir} already exists")
    run_dir.mkdir()
    return run_dir


def n_threads() -> int:
    return int(os.environ.get("XAU_NUM_THREADS", "4"))
