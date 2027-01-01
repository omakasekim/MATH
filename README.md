# MATH: Unified Mathematical Foundations & Visual Computing Suite

[![CI](https://github.com/omakasekim/MATH/actions/workflows/ci.yml/badge.svg)](https://github.com/omakasekim/MATH/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)
[![Korean Docs](https://img.shields.io/badge/docs-%ED%95%9C%EA%B5%AD%EC%96%B4-brightgreen.svg)](./README.ko.md)

A unified monorepo bringing together the monumental works of mathematical giants—Euclid, Newton, Cantor, Hilbert, Einstein, and Heisenberg—alongside an advanced computational mathematical animation engine.

Every book directory contains a readable digital edition, the mathematics of the work as tested Python code, vector figures, unit tests, and HTML and PDF export.

## Repository Directory

| Sub-Directory | Theoretical Focus & Foundations | Interactive Book & Proof CLI | Key Test Suite |
| :--- | :--- | :--- | :--- |
| **[`Euclid/`](./Euclid)** | Axiomatic planar geometry, compass-and-straightedge constructions, infinite primes proof, Pythagorean theorem | `python3 -m Euclid.euclid.cli serve` | `tests/test_proofs.py` |
| **[`Newton/`](./Newton)** | Laws of motion, equal areas (Proposition 1), inverse-square law (Proposition 11), numerical Kepler orbits | `python3 -m Newton.newton.cli serve` | `tests/test_mechanics.py` |
| **[`Cantor/`](./Cantor)** | Transfinite set theory, Cantor diagonal argument, cardinality hierarchy ($\aleph_0 < 2^{\aleph_0}$) | `python3 -m Cantor.cantor.cli serve` | `tests/test_set_theory.py` |
| **[`Hilbert/`](./Hilbert)** | Axiomatic geometry, inner product spaces, Gram-Schmidt orthonormalization, the 23 problems | `python3 -m Hilbert.hilbert.cli serve` | `tests/test_foundations.py` |
| **[`Einstein/`](./Einstein)** | Lorentz transformations, relativistic dynamics, perihelion precession, light deflection | `python3 -m Einstein.einstein.cli serve` | `tests/test_relativity.py` |
| **[`Heisenberg/`](./Heisenberg)** | Non-commutative operator algebras, matrix mechanics, commutator brackets $[X, P] = i\hbar$ | `python3 -m Heisenberg.heisenberg.cli serve` | `tests/test_matrix_mechanics.py` |
| **[`math-video-engine/`](./math-video-engine)**| Standalone mathematical animation and video synthesis engine (Fourier, linear algebra, Goldbach) | `python3 -m math_video_engine.cli --help` | `tests/test_scenes.py` |

## Quick Start & Verification

### Cloning the Repository

```bash
git clone https://github.com/omakasekim/MATH.git
cd MATH
```

### Running All Unit Test Suites

Run the unified verification harness (syntax check, all 6 foundational proof suites with `-W error`, CLI subcommand & HTML export smoke tests):

```bash
python3 -W error scripts/verify_all.py
# Or run everything including math-video-engine (148 pytest cases; needs numpy, pillow, and pytest):
make verify
```

Each mathematical proof module can also be tested individually:

```bash
# Euclid
cd Euclid && python3 -W error -m unittest discover tests && cd ..

# Newton
cd Newton && python3 -W error -m unittest discover tests && cd ..

# Cantor
cd Cantor && python3 -W error -m unittest discover tests && cd ..

# Hilbert
cd Hilbert && python3 -W error -m unittest discover tests && cd ..

# Einstein
cd Einstein && python3 -W error -m unittest discover tests && cd ..

# Heisenberg
cd Heisenberg && python3 -W error -m unittest discover tests && cd ..

# Math Video Engine (requires numpy, pillow, pytest)
cd math-video-engine && python3 -m pip install -e ".[dev]" && pytest -W error && cd ..
```

### Launching Interactive Books Locally

Each digital edition has responsive vector graphics and formulas rendered by KaTeX, which the browser loads from the jsDelivr CDN. The Euclid and Newton editions also have live laboratories on a canvas:

```bash
# Euclid's Elements
python3 -m Euclid.euclid.cli serve --port 8080

# Newton's Principia Mathematica
python3 -m Newton.newton.cli serve --port 8081

# Cantor's Transfinite Set Theory
python3 -m Cantor.cantor.cli serve --port 8082

# Hilbert's Foundations of Geometry & Analysis
python3 -m Hilbert.hilbert.cli serve --port 8083

# Einstein's Differential Geometry of Relativity
python3 -m Einstein.einstein.cli serve --port 8084

# Heisenberg's Matrix Mechanics & Commutation Relations
python3 -m Heisenberg.heisenberg.cli serve --port 8085
```

### Exporting Standalone Books (HTML & PDF)

PDF export uses an installed Chrome or Chromium. Without one, the book is written as HTML, which any browser can print to PDF.

```bash
# Export Euclid's Elements to publication PDF
python3 -m Euclid.euclid.cli export --out Euclid_Elements.pdf

# Export Newton's Principia to publication PDF
python3 -m Newton.newton.cli export --out Newton_Principia.pdf

# Export Cantor's Set Theory to publication PDF
python3 -m Cantor.cantor.cli export --out Cantor_Set_Theory.pdf

# Every edition exports the same way, for example Hilbert as HTML
python3 -m Hilbert.hilbert.cli export --out Hilbert_Grundlagen.html
```

## Structure & Architecture

```
MATH/
├── LICENSE
├── README.md
├── Euclid/
│   ├── euclid/
│   │   ├── axioms.py
│   │   ├── geometry.py
│   │   ├── proofs.py
│   │   ├── visualizer.py
│   │   ├── book.py
│   │   └── cli.py
│   └── tests/
├── Newton/
│   ├── newton/
│   │   ├── mechanics.py
│   │   ├── propositions.py
│   │   ├── visualizer.py
│   │   ├── book.py
│   │   └── cli.py
│   └── tests/
├── Cantor/
│   ├── cantor/
│   └── tests/
├── Hilbert/
│   ├── hilbert/
│   └── tests/
├── Einstein/
│   ├── einstein/
│   └── tests/
├── Heisenberg/
│   ├── heisenberg/
│   └── tests/
└── math-video-engine/
    ├── src/math_video_engine/
    └── tests/
```

## License

MIT License - Copyright (c) 2026 Jeong Hoon Kim. See `LICENSE` for details.
