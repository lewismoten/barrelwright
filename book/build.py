#!/usr/bin/env python3
"""Build The Barrelwright Manual from book/manifest.json's chapter list.

Order lives in manifest.json, not in filenames -- inserting a chapter
anywhere is an edit to that one array, never a file rename. Missing image
files referenced in chapter markdown render as a visible placeholder box in
the PDF (via a small LaTeX/pandoc filter-free trick: a bordered table cell
with the caption and the literal path) rather than silently breaking the
build or silently omitting the figure -- a missing illustration should be
obvious to a reader and a builder both, per the project's general "no
silent placeholders" standard elsewhere in this repo's docs.

Usage:
    python3 book/build.py            # builds book/build/barrelwright-book.pdf
    python3 book/build.py --md-only  # stops after the combined Markdown,
                                      # no pandoc/PDF step (useful without
                                      # pandoc installed, or for review)
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parent
REPO_ROOT = BOOK_DIR.parent
BUILD_DIR = BOOK_DIR / "build"

IMAGE_REF_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def load_manifest() -> dict:
    return json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))


def placeholder_block(alt_text: str, image_path: str) -> str:
    """A visible 'missing figure' block, rendered as a Markdown table so it
    survives plain-Markdown review as well as the pandoc PDF pass."""
    caption = alt_text or "(no caption given)"
    return (
        "\n\n> **[MISSING FIGURE]** `" + image_path + "`\n"
        ">\n"
        "> Caption: " + caption + "\n"
        ">\n"
        "> See `book/images/NEEDED-IMAGES.md` / `.csv` for the prompt to "
        "generate this illustration.\n\n"
    )


_SVG_CACHE: dict[Path, Path | None] = {}


def rasterize_svg(svg_path: Path) -> str | None:
    """Convert an SVG figure to a PNG in book/build/images/ via
    rsvg-convert, so pandoc+xelatex can embed it (pandoc's LaTeX PDF path
    doesn't read SVG directly). Returns a path string relative to
    book/build/ (where the combined Markdown lives), or None if no
    converter is available -- callers fall back to the raw SVG path, which
    still works fine for a Markdown/HTML read-through."""
    cached = _SVG_CACHE.get(svg_path)
    if cached is not None:
        return str(cached) if cached else None
    images_dir = BUILD_DIR / "images"
    images_dir.mkdir(parents=True, exist_ok=True)
    out_path = images_dir / (svg_path.stem + ".png")
    if out_path.exists() and out_path.stat().st_mtime >= svg_path.stat().st_mtime:
        _SVG_CACHE[svg_path] = out_path
        return str(out_path.relative_to(BUILD_DIR))
    if shutil.which("rsvg-convert") is None:
        _SVG_CACHE[svg_path] = None
        return None
    result = subprocess.run(
        ["rsvg-convert", "-w", "1200", str(svg_path), "-o", str(out_path)],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(f"rsvg-convert failed for {svg_path}: {result.stderr}",
              file=sys.stderr)
        _SVG_CACHE[svg_path] = None
        return None
    _SVG_CACHE[svg_path] = out_path
    return str(out_path.relative_to(BUILD_DIR))


def resolve_chapter(markdown: str, chapter_dir: Path) -> str:
    """Replace image references to files that don't exist yet with a visible
    placeholder block, and rewrite existing-image paths to be relative to
    the combined book's build directory."""

    def _sub(match: re.Match) -> str:
        alt_text, rel_path = match.group(1), match.group(2)
        if rel_path.startswith(("http://", "https://")):
            return match.group(0)
        candidate = (chapter_dir / rel_path).resolve()
        if candidate.exists():
            if candidate.suffix.lower() == ".svg":
                converted = rasterize_svg(candidate)
                if converted is not None:
                    return f"![{alt_text}]({converted})"
                # No converter available (e.g. --md-only review): keep the
                # SVG path as-is, it's still correct for a browser/editor.
            try:
                rel_to_build = candidate.relative_to(REPO_ROOT)
            except ValueError:
                rel_to_build = candidate
            return f"![{alt_text}](../../{rel_to_build})"
        return placeholder_block(alt_text, rel_path)

    return IMAGE_REF_RE.sub(_sub, markdown)


def build_markdown(manifest: dict) -> str:
    parts: list[str] = []
    for entry in manifest["chapters"]:
        chapter_path = (BOOK_DIR / entry["file"]).resolve()
        if not chapter_path.exists():
            parts.append(
                f"\n\n# [MISSING CHAPTER: {entry['id']}]\n\n"
                f"> Expected at `{entry['file']}` — not yet written.\n\n"
            )
            continue
        raw = chapter_path.read_text(encoding="utf-8")
        parts.append(resolve_chapter(raw, chapter_path.parent))
        parts.append("\n\n\\newpage\n\n")
    return "".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md-only", action="store_true")
    args = ap.parse_args()

    manifest = load_manifest()
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    combined_md = BUILD_DIR / "barrelwright-book.md"
    combined_md.write_text(build_markdown(manifest), encoding="utf-8")
    print(f"Wrote {combined_md} ({combined_md.stat().st_size} bytes)")

    if args.md_only:
        return 0

    pdf_path = BUILD_DIR / "barrelwright-book.pdf"
    title = manifest.get("title", "Untitled")
    subtitle = manifest.get("subtitle", "")
    author = manifest.get("author", "")
    cmd = [
        "pandoc",
        str(combined_md),
        "-o",
        str(pdf_path),
        "--toc",
        "--toc-depth=2",
        f"--metadata=title:{title}",
        f"--metadata=subtitle:{subtitle}",
        f"--metadata=author:{author}",
        "--pdf-engine=xelatex",
    ]
    result = subprocess.run(cmd, cwd=BUILD_DIR, capture_output=True, text=True)
    if result.returncode != 0:
        print("pandoc failed, retrying without xelatex (no font dependency):",
              file=sys.stderr)
        cmd = [c for c in cmd if c != "--pdf-engine=xelatex"]
        result = subprocess.run(cmd, cwd=BUILD_DIR, capture_output=True, text=True)
    print(result.stdout)
    print(result.stderr, file=sys.stderr)
    if result.returncode != 0:
        print("pandoc PDF build failed; combined Markdown is still available "
              f"at {combined_md}", file=sys.stderr)
        return result.returncode
    print(f"Wrote {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
