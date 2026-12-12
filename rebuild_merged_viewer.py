#!/usr/bin/env python3
"""
rebuild_merged_viewer.py — single-file viewer builder
=====================================================
Rebuilds ``interactive_3d_merged.html`` from ``interactive_3d.html``
(freshly written by make_interactive_viewer.py):

* inlines Three.js r147 + OrbitControls (no external files, no CDN),
* inlines all 9 textures from interactive/textures/ as base64 data URIs
  in a ``TEXTURES`` dict, and points the loader at it,
* keeps the planet data (incl. the per-planet atmosphere-glow colour)
  from interactive_3d.html.

Run after make_interactive_viewer.py:

    python make_interactive_viewer.py
    python rebuild_merged_viewer.py

Then double-click interactive_3d_merged.html — it works alone, no
other files needed. Earth keeps its real NASA Blue Marble texture
(interactive/textures/earth.jpg is never regenerated — see
make_interactive_viewer.py).
"""
import base64
from pathlib import Path

BASE = Path(__file__).resolve().parent
HTML = BASE / "interactive_3d.html"
MERGED = BASE / "interactive_3d_merged.html"
VENDOR = BASE / "interactive" / "vendor"
TEX_DIR = BASE / "interactive" / "textures"


def main():
    html = HTML.read_text(encoding="utf-8")

    three = (VENDOR / "three.min.js").read_text(encoding="utf-8")
    orbit = (VENDOR / "controls" / "OrbitControls.js").read_text(
        encoding="utf-8")
    if '<script src="./interactive/vendor/three.min.js"></script>' not in html:
        raise SystemExit("interactive_3d.html does not have the expected "
                         "vendor script tags — run make_interactive_viewer.py first")
    html = html.replace(
        '<script src="./interactive/vendor/three.min.js"></script>',
        "<script>\n" + three + "\n</script>")
    html = html.replace(
        '<script src="./interactive/vendor/controls/OrbitControls.js"></script>',
        "<script>\n" + orbit + "\n</script>")

    files = sorted(p.name for p in TEX_DIR.glob("*.jpg"))
    entries = []
    for f in files:
        b64 = base64.b64encode((TEX_DIR / f).read_bytes()).decode("ascii")
        entries.append(f'"{f}": "data:image/jpeg;base64,{b64}"')
    textures = "const TEXTURES = {\n" + ",\n".join(entries) + "\n};\n"
    if "loader.load('./interactive/textures/' + p.file," not in html:
        raise SystemExit("interactive_3d.html loader line not found — "
                         "run make_interactive_viewer.py first")
    html = html.replace("loader.load('./interactive/textures/' + p.file,",
                        "loader.load(TEXTURES[p.file],")
    html = html.replace("const PLANETS = ", textures + "const PLANETS = ", 1)

    MERGED.write_text(html, encoding="utf-8")
    print(f"Wrote {MERGED} ({MERGED.stat().st_size:,} bytes), "
          f"{len(files)} textures inlined: {', '.join(files)}")


if __name__ == "__main__":
    main()
