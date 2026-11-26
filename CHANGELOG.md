# Changelog

All notable changes to the `MATH` monorepo are documented in this file.

## [0.2.0] - 2026-11-27

### Added
- Unified zero-dependency verification harness (`scripts/verify_all.py`) covering bytecode compilation across all Python modules, strict `-W error` `unittest` execution for all 6 foundational suites (40 tests), CLI subcommand checks, standalone HTML book export verification, and optional `math-video-engine` `pytest` execution (83 tests).
- Root `Makefile` (`test-foundations`, `test-video`, `verify`, `clean`).
- Real multi-version Python CI workflow (`.github/workflows/ci.yml`) testing Python 3.11, 3.12, and 3.13 for both the foundational proof suites and `math-video-engine`.
- Korean documentation (`README.ko.md`).

### Fixed
- Fixed Python 3.11 `SyntaxError` in `Hilbert/hilbert/book.py` caused by a backslash inside an f-string expression (PEP 701).
- Replaced legacy GitLab clone URLs across the root and all 7 sub-package READMEs with the canonical GitHub repository URL (`https://github.com/omakasekim/MATH.git`).
- Replaced the unused Rust/Docker CI workflow template with active Python verification jobs.
- Ignored `.venv/`, `venv/`, and `uv.lock` in `.gitignore`.

## [0.1.0] - 2026-11-06

### Added
- Initial monorepo release containing `Euclid`, `Newton`, `Cantor`, `Hilbert`, `Einstein`, `Heisenberg`, and `math-video-engine`.
