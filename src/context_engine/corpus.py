# ABOUTME: Fetches the demo codebase, AWS CardDemo, at one pinned commit.
# ABOUTME: The code is Apache-2.0 and is downloaded, never vendored into this repository.
from __future__ import annotations

import subprocess
from pathlib import Path

REPOSITORY = "https://github.com/aws-samples/aws-mainframe-modernization-carddemo"
COMMIT = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"
ROOT = Path(__file__).resolve().parents[2]
CORPUS_DIR = ROOT / "data" / "carddemo"


def _git(*args: str, cwd: Path) -> str:
    done = subprocess.run(
        ["git", "-c", "core.hooksPath=/dev/null", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if done.returncode != 0:
        raise RuntimeError(f"git {args[0]} failed: {done.stderr.strip()}")
    return done.stdout.strip()


def ensure_corpus(directory: Path = CORPUS_DIR) -> Path:
    """Return the CardDemo checkout, downloading the pinned commit when it is absent.

    Raises:
        RuntimeError: If the download fails or the checkout is at another commit.
    """
    if not (directory / ".git").exists():
        print(f"Downloading CardDemo {COMMIT[:12]} (about 5 MB)", flush=True)
        directory.mkdir(parents=True, exist_ok=True)
        _git("init", "-q", cwd=directory)
        _git("fetch", "-q", "--depth", "1", REPOSITORY, COMMIT, cwd=directory)
        _git("checkout", "-q", "FETCH_HEAD", cwd=directory)
    head = _git("rev-parse", "HEAD", cwd=directory)
    if head != COMMIT:
        raise RuntimeError(
            f"{directory} is at {head}, expected {COMMIT}; remove it and fetch again"
        )
    return directory
