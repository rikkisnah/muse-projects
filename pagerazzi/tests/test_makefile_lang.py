"""Makefile `LANG`: the shell's locale must not reach tesseract.

`LANG` is the standard locale variable (e.g. en_US.UTF-8 in most
shells) and make imports environment variables, so `LANG ?= eng`
silently kept the shell value and passed it as `tesseract -l
en_US.UTF-8`, which is not a tesseract language (observed failure
after a 340-page capture: PDF written, Markdown OCR died on page 1).

Runs `make -n` (dry run) against a copy of the Makefile in a tmp
dir; nothing is converted and no real output is touched.
"""

import os
import shutil
import subprocess
from pathlib import Path

MAKEFILE = Path(__file__).resolve().parent.parent / "Makefile"


def _dry_convert(root: Path, *args: str,
                 env_lang=None) -> subprocess.CompletedProcess:
    shutil.copy(MAKEFILE, root / "Makefile")
    env = {k: v for k, v in os.environ.items() if k != "LANG"}
    if env_lang is not None:
        env["LANG"] = env_lang
    return subprocess.run(
        ["make", "-n", "convert", *args],
        cwd=root, env=env, capture_output=True, text=True,
    )


def test_shell_locale_lang_does_not_leak_into_convert(tmp_path):
    result = _dry_convert(tmp_path, env_lang="en_US.UTF-8")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "--lang eng" in result.stdout
    assert "--lang en_US.UTF-8" not in result.stdout


def test_command_line_lang_still_overrides_default(tmp_path):
    result = _dry_convert(tmp_path, "LANG=deu", env_lang="en_US.UTF-8")

    assert result.returncode == 0, result.stdout + result.stderr
    assert "--lang deu" in result.stdout
