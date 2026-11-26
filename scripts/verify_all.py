#!/usr/bin/env python3
"""Unified verification harness for the MATH monorepo.

Runs:
  1. Syntax and warning-free compilation across every Python source file.
  2. Strict `-W error` unittest suites for all 6 foundational mathematics packages.
  3. End-to-end CLI subcommand and standalone HTML book export checks.
  4. Optional `math-video-engine` pytest verification (`--with-video-engine`).
"""

from __future__ import annotations

import argparse
import os
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

FOUNDATION_PACKAGES: tuple[tuple[str, str, list[str]], ...] = (
    ("Euclid", "Euclid.euclid.cli", ["list"]),
    ("Newton", "Newton.newton.cli", ["list"]),
    ("Cantor", "Cantor.cantor.cli", ["pairing", "3", "4"]),
    ("Hilbert", "Hilbert.hilbert.cli", ["problems"]),
    ("Einstein", "Einstein.einstein.cli", ["boost", "--beta", "0.6", "--ct", "1.0", "--x", "0.0"]),
    ("Heisenberg", "Heisenberg.heisenberg.cli", ["commutator", "--dimension", "4"]),
)


def check_syntax() -> int:
    """Compile all first-party Python files in the monorepo."""
    targets = [
        REPO_ROOT / pkg for pkg, _, _ in FOUNDATION_PACKAGES
    ] + [REPO_ROOT / "math-video-engine" / "src", REPO_ROOT / "math-video-engine" / "tests", REPO_ROOT / "scripts"]
    compiled = 0
    for root in targets:
        if not root.exists():
            continue
        for py_file in sorted(root.rglob("*.py")):
            if ".venv" in py_file.parts or "__pycache__" in py_file.parts:
                continue
            py_compile.compile(str(py_file), doraise=True)
            compiled += 1
    print(f"[syntax] Compiled {compiled} Python files with 0 errors.")
    return compiled


def run_foundation_tests() -> None:
    """Run all 6 foundational stdlib unittest suites with -W error."""
    for pkg, _, _ in FOUNDATION_PACKAGES:
        pkg_dir = REPO_ROOT / pkg
        cmd = [sys.executable, "-W", "error", "-m", "unittest", "discover", "-s", "tests", "-v"]
        print(f"\n[unittest] Running {pkg} suite...")
        proc = subprocess.run(cmd, cwd=pkg_dir, check=False)
        if proc.returncode != 0:
            raise SystemExit(f"Foundation test suite failed for {pkg} (exit {proc.returncode})")


def run_cli_and_export_smoke() -> None:
    """Exercise each foundational CLI entrypoint and verify standalone HTML book export."""
    env = os.environ.copy()
    env["PYTHONPATH"] = str(REPO_ROOT)
    with tempfile.TemporaryDirectory(prefix="math_verify_") as tmpdir:
        tmp_path = Path(tmpdir)
        for pkg, module, args in FOUNDATION_PACKAGES:
            cmd = [sys.executable, "-W", "error", "-m", module, *args]
            proc = subprocess.run(cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False)
            if proc.returncode != 0 or not proc.stdout.strip():
                raise SystemExit(
                    f"CLI check failed for {module} {args} (exit {proc.returncode}):\n"
                    f"stdout={proc.stdout}\nstderr={proc.stderr}"
                )

            out_html = tmp_path / f"{pkg.lower()}_book.html"
            export_cmd = [sys.executable, "-W", "error", "-m", module, "export", "--output", str(out_html)]
            export_proc = subprocess.run(
                export_cmd, cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False
            )
            if export_proc.returncode != 0 or not out_html.exists() or out_html.stat().st_size < 1024:
                raise SystemExit(
                    f"HTML export check failed for {module} (exit {export_proc.returncode}, "
                    f"exists={out_html.exists()}, size={out_html.stat().st_size if out_html.exists() else 0}):\n"
                    f"stderr={export_proc.stderr}"
                )
            print(f"[cli+export] {pkg}: CLI OK, exported {out_html.stat().st_size:,} bytes HTML.")


def run_video_engine_tests() -> None:
    """Run math-video-engine pytest suite with -W error."""
    engine_dir = REPO_ROOT / "math-video-engine"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(engine_dir / "src")
    cmd = [sys.executable, "-m", "pytest", "-W", "error", "-v"]
    print("\n[pytest] Running math-video-engine suite...")
    proc = subprocess.run(cmd, cwd=engine_dir, env=env, check=False)
    if proc.returncode != 0:
        raise SystemExit(f"math-video-engine pytest suite failed (exit {proc.returncode})")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify all MATH packages, CLIs, and exports.")
    parser.add_argument(
        "--with-video-engine",
        action="store_true",
        help="Also run the math-video-engine pytest suite (requires numpy, pillow, pytest).",
    )
    args = parser.parse_args()

    check_syntax()
    run_foundation_tests()
    run_cli_and_export_smoke()
    if args.with_video_engine:
        run_video_engine_tests()

    print("\n[ok] All MATH verification gates passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
