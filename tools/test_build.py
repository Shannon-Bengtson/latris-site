"""Tests of tools/build.py that need nothing installed: `python3 tools/test_build.py` (or pytest).

check.yml runs it on every pull request. A Windows checkout (core.autocrlf=true) has CRLF line endings,
so what the build stamps and writes there must match what it does on Linux.
"""

from __future__ import annotations

import importlib.util
import sys
import tempfile
from pathlib import Path

_spec = importlib.util.spec_from_file_location("site_build", Path(__file__).with_name("build.py"))
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)


def test_the_stamp_ignores_line_endings() -> None:
    with tempfile.TemporaryDirectory() as d:
        lf, crlf = Path(d, "lf.css"), Path(d, "crlf.css")
        lf.write_bytes(b"body {\n  margin: 0;\n}\n")
        crlf.write_bytes(b"body {\r\n  margin: 0;\r\n}\r\n")
        assert build.content_hash(lf) == build.content_hash(crlf)


def test_the_stamp_is_the_content_hash_on_an_lf_checkout() -> None:
    # On Linux the stamp is unchanged: the sha256 of the file's bytes, as before.
    import hashlib

    for rel in ("assets/site.css", "assets/site.js"):
        raw = (build.SITE / rel).read_bytes()
        if b"\r\n" not in raw:
            assert build.asset_version(rel) == hashlib.sha256(raw).hexdigest()[:10]


def test_pages_are_written_with_lf() -> None:
    with tempfile.TemporaryDirectory() as d:
        page = Path(d, "index.html")
        build.write_page(page, "<p>\none\n</p>\n")
        assert b"\r" not in page.read_bytes()


if __name__ == "__main__":
    tests = [f for name, f in sorted(globals().items()) if name.startswith("test_") and callable(f)]
    for t in tests:
        t()
    print(f"{len(tests)} passed")
    sys.exit(0)
