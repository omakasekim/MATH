# Changelog

All notable changes to the `MATH` monorepo are documented in this file.

## [0.2.1] - 2027-01-02

Package versions: `math-video-engine` 0.1.1; `Euclid`, `Newton`, `Cantor`, `Hilbert`, `Einstein`, and `Heisenberg` 1.0.1.

### Fixed: `math-video-engine`
- Objects are on screen only from the moment they are added or animated until they are removed. Before, every object of a scene was drawn from the first frame, and changes made between two animations showed from the start.
- `Transform` changes one shape into another (curves, polygons, lines, circles, arcs, text, and whole groups). Before, it changed only the color of most objects, so the Taylor, Riemann, tangent, and harmonic scenes never changed shape.
- `FadeIn`, `FadeOut`, and `Create` work on groups, and `ApplyMatrix` moves lines, curves, polygons, text, and the tick marks of a `NumberPlane`.
- Curves, arcs, and text can be scaled and rotated; `NumberLine` uses `unit_size` and its tick marks follow it.
- Translucent shapes blend with what is below them, `font_size` is used, and text and lines keep their proportions at every resolution. This needs Pillow 10.1 or newer.
- GIF files last as long as the video they come from. A 60 fps GIF ran at a fraction of its speed.
- MP4 export accepts frames without an alpha channel, reports why FFmpeg failed, and no longer stops when FFmpeg writes a long log.
- Scenes: the colliding blocks are simulated (31 collisions for a mass ratio of 100), the logistic map shows its real period doubling, gradient descent follows the gradient, the epicycles trace a closed curve, both Goldbach examples are shown, and the 100 prisoners formula gives 31.18%.

### Fixed: books
- Euclid: the square on AB in Proposition I.47 is labeled as in the proof, Proposition I.1 fits its figure, figures scale with the requested size, and circle intersections are right at small and large scales.
- Newton: the orbit laboratory draws the ellipse of the orbit (it drew a circle) and goes on sweeping areas after the eccentricity is changed; Proposition 1 gives as many points as asked for; `orbit` reports the largest error and refuses an eccentricity outside 0 to 0.9.
- Cantor: sequences with other digits, and negative depths, are refused.
- Hilbert: the Cauchy-Schwarz and parallelogram checks, `normalize`, and Gram-Schmidt are right for small and large vectors; the Pasch and Desargues figures are computed, so the marked points lie on their lines.
- Einstein: orbits are integrated with a 4th-order method. The old method's own error was about 40 times Mercury's precession. `precession` now shows both the formula and the integrated orbit, 42.98 arcseconds per century each.
- Heisenberg: the uncertainty check accepts states that are not normalized, works in SI units, and refuses states that reach the highest level of the truncated matrices, where it gave wrong answers.
- All: wrong input gives a one-line error instead of a traceback, export reports the size of the file, PDF export falls back to HTML if Chrome fails, and the figures are valid SVG files.

### Changed
- READMEs say what the code does. Removed claims of features that are not there, such as curvature tensors, spectral decomposition, and sliders in every edition.
- Tests: 99 for the books (40 before) and 148 for `math-video-engine` (83 before).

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
