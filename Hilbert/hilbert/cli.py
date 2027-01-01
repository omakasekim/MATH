import argparse
import os
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Optional
from .book import HilbertBookGenerator
from .foundations import HILBERT_GEOMETRY_AXIOMS, HILBERT_PROBLEMS_HIGHLIGHTS, HilbertSpaceEngine, HilbertVector

class HilbertHTTPHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        gen = HilbertBookGenerator()
        html_bytes = gen.generate_html().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html_bytes)))
        self.end_headers()
        self.wfile.write(html_bytes)

    def log_message(self, format, *args):
        pass

def cmd_serve(args):
    server = HTTPServer(("127.0.0.1", args.port), HilbertHTTPHandler)
    print("=== David Hilbert: Grundlagen & Functional Analysis Server ===")
    print(f"Listening on http://localhost:{args.port}/")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("\nServer shut down.")

def cmd_ortho(args):
    print("=== Gram-Schmidt Orthonormalization in Hilbert Space ===")
    raw = [
        HilbertVector([1.0, 1.0, 0.0]),
        HilbertVector([1.0, 0.0, 1.0]),
        HilbertVector([0.0, 1.0, 1.0]),
    ]
    ortho = HilbertSpaceEngine.gram_schmidt(raw)
    for i, v in enumerate(ortho):
        comps = [f"{c:.4f}" for c in v.components]
        print(f"  e_{i+1}: ({', '.join(comps)}), norm = {v.norm():.6f}")

    # Verify orthogonality
    print("-" * 50)
    print(f"  <e1, e2> = {ortho[0].inner_product(ortho[1]):.2e}")
    print(f"  <e1, e3> = {ortho[0].inner_product(ortho[2]):.2e}")
    print(f"  <e2, e3> = {ortho[1].inner_product(ortho[2]):.2e}")

def cmd_problems(args):
    print("=== David Hilbert's 23 Problems (Key Highlights) ===")
    for p in HILBERT_PROBLEMS_HIGHLIGHTS:
        print(f"\n[Problem {p.number}] {p.title} ({p.field})")
        print(f"  Description: {p.description}")
        print(f"  Status: {p.status}")

def _find_chrome() -> Optional[str]:
    """Path of an installed Chrome or Chromium, or None."""
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    return next((path for path in candidates if path and os.path.exists(path)), None)

def _print_pdf(chrome: str, content: str, out_file: str) -> bool:
    """Print the HTML to a PDF with headless Chrome; False if Chrome could not do it."""
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(content)
    try:
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={os.path.abspath(out_file)}",
                tmp.name,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
        )
        return os.path.exists(out_file)
    except (OSError, subprocess.SubprocessError):
        return False
    finally:
        os.remove(tmp.name)

def _export_output(content: str, out_file: str, label: str = "book"):
    """Write the book as HTML, or as PDF when the file name ends in .pdf and Chrome is there."""
    if out_file.lower().endswith(".pdf"):
        chrome = _find_chrome()
        if chrome and _print_pdf(chrome, content, out_file):
            print(f"[OK] Exported interactive {label} to PDF: {out_file} ({os.path.getsize(out_file):,} bytes)")
            return
        reason = "Chrome could not print the PDF" if chrome else "Chrome or Chromium not found"
        out_file = out_file[:-4] + ".html"
        print(f"[INFO] {reason}; exporting HTML instead.")

    with open(out_file, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"[OK] Exported interactive {label} to {out_file} ({os.path.getsize(out_file):,} bytes)")

def cmd_export(args):
    gen = HilbertBookGenerator()
    content = gen.generate_html()
    _export_output(content, args.output, label="Hilbert book")

def main():
    parser = argparse.ArgumentParser(
        prog="hilbert",
        description="David Hilbert: Grundlagen der Geometrie & Functional Analysis Suite",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # serve
    p_serve = subparsers.add_parser("serve", help="Launch interactive web reader")
    p_serve.add_argument("--port", type=int, default=8082, help="HTTP port")
    p_serve.set_defaults(func=cmd_serve)

    # ortho
    p_ortho = subparsers.add_parser("ortho", help="Run Gram-Schmidt orthonormalization")
    p_ortho.set_defaults(func=cmd_ortho)

    # problems
    p_prob = subparsers.add_parser("problems", help="Display highlights of the 23 mathematical problems")
    p_prob.set_defaults(func=cmd_problems)

    # export
    p_exp = subparsers.add_parser("export", help="Export HTML book")
    p_exp.add_argument("-o", "--output", default="hilbert_grundlagen.html", help="Output path")
    p_exp.set_defaults(func=cmd_export)

    args = parser.parse_args()
    try:
        args.func(args)
    except (OSError, OverflowError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: error: {error}\n")

if __name__ == "__main__":
    main()
