"""Makefile cleanup targets: `clean`, `clean-run`, `distclean`.

Runs make against a copy of the Makefile in a tmp dir so the
project's real output/, .venv and chrome-profile/ are never
touched.
"""

import shutil
import subprocess
from pathlib import Path

MAKEFILE = Path(__file__).resolve().parent.parent / "Makefile"


def _seed(root: Path) -> dict[str, Path]:
    shutil.copy(MAKEFILE, root / "Makefile")
    paths = {
        "shot": root / "output/test-screenshots/page-001.png",
        "pdf": root / "output/test.pdf",
        "md": root / "output/test.md",
        "gitkeep": root / "output/.gitkeep",
        "book_pdf": root / "output/book1.pdf",
        "book_shot": root / "output/book1-screenshots/page-001.png",
    }
    for path in paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    return paths


def _make(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["make", *args], cwd=root, capture_output=True, text=True
    )


def _clean(root: Path) -> subprocess.CompletedProcess:
    return _make(root, "clean")


def test_clean_removes_only_local_test_outputs(tmp_path):
    paths = _seed(tmp_path)

    result = _clean(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert not (tmp_path / "output/test-screenshots").exists()
    assert not paths["pdf"].exists()
    assert not paths["md"].exists()
    assert paths["gitkeep"].exists()
    assert paths["book_pdf"].exists()
    assert paths["book_shot"].exists()


def test_clean_is_a_noop_when_nothing_to_remove(tmp_path):
    _seed(tmp_path)
    assert _clean(tmp_path).returncode == 0

    result = _clean(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr


def _seed_run(root: Path, name: str) -> dict[str, Path]:
    paths = {
        "shot": root / f"output/{name}-screenshots/page-001.png",
        "pdf": root / f"output/{name}.pdf",
        "md": root / f"output/{name}.md",
    }
    for path in paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    return paths


def test_clean_run_removes_only_the_named_run(tmp_path):
    paths = _seed(tmp_path)
    run = _seed_run(tmp_path, "gxh")

    result = _make(tmp_path, "clean-run", "RUN_NAME=gxh")

    assert result.returncode == 0, result.stdout + result.stderr
    assert not (tmp_path / "output/gxh-screenshots").exists()
    assert not run["pdf"].exists()
    assert not run["md"].exists()
    assert paths["book_shot"].exists()
    assert paths["book_pdf"].exists()
    assert paths["gitkeep"].exists()


def test_clean_run_is_a_noop_when_run_absent(tmp_path):
    _seed(tmp_path)

    result = _make(tmp_path, "clean-run", "RUN_NAME=gxh")

    assert result.returncode == 0, result.stdout + result.stderr


def _seed_scratch(root: Path) -> dict[str, Path]:
    paths = {
        "venv": root / ".venv/bin/python",
        "profile": root / "chrome-profile/Cookies",
        "canary": root / "output/canary-20260101-000000/capture.pdf",
        "pycache": root / "captureloop/__pycache__/loop.cpython.pyc",
    }
    for path in paths.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    return paths


def test_distclean_removes_generated_state_keeps_sources(tmp_path):
    paths = _seed(tmp_path)
    _seed_run(tmp_path, "gxh")
    scratch = _seed_scratch(tmp_path)

    result = _make(tmp_path, "distclean")

    assert result.returncode == 0, result.stdout + result.stderr
    assert not (tmp_path / ".venv").exists()
    assert not (tmp_path / "chrome-profile").exists()
    assert not scratch["canary"].exists()
    assert not (tmp_path / "captureloop/__pycache__").exists()
    assert not paths["book_pdf"].exists()
    assert paths["gitkeep"].exists()
    assert (tmp_path / "Makefile").exists()
    assert (tmp_path / "output").is_dir()


def test_distclean_is_a_noop_when_already_scratch(tmp_path):
    _seed(tmp_path)
    assert _make(tmp_path, "distclean").returncode == 0

    result = _make(tmp_path, "distclean")

    assert result.returncode == 0, result.stdout + result.stderr
