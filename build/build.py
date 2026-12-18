#!/usr/bin/env python3
"""Build the book PDF from the Markdown chapters.

  python3 build/build.py                 # all chapters -> dist/book.pdf
  python3 build/build.py --only 05       # one chapter  -> dist/05-....pdf

Needs: Python 3 with markdown-it-py (and pygments for code colors), and Google
Chrome. The Markdown in book/ is the source of truth; this script only reads it.

Footnotes: GitHub-style `[^id]` references and `[^id]: text` definitions.
In the PDF they become numbered notes at the end of each chapter.
"""
import argparse
import html
import pathlib
import re
import shutil
import subprocess
import sys

from markdown_it import MarkdownIt

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOOK = ROOT / "book"
DIST = ROOT / "dist"
CSS = pathlib.Path(__file__).resolve().parent / "book.css"

FN_DEF = re.compile(r"^\[\^([^\]]+)\]:[ \t]*(.*)$")
FN_REF = re.compile(r"\[\^([^\]]+)\]")


def highlight(code, lang, _attrs):
    try:
        from pygments import highlight as hl
        from pygments.formatters import HtmlFormatter
        from pygments.lexers import get_lexer_by_name

        lexer = get_lexer_by_name(lang) if lang else None
        if lexer is None:
            return ""
        return hl(code, lexer, HtmlFormatter(nowrap=True, classprefix="tok-"))
    except Exception:
        return ""  # markdown-it escapes the code itself


# Curly quotes in the PDF only; the Markdown keeps straight quotes.
md = MarkdownIt("commonmark", {"html": True, "highlight": highlight, "typographer": True}).enable(
    ["table", "strikethrough", "smartquotes"]
)


def pdf_image(rel, max_width=1500, min_bytes=150_000):
    """Return a file URI for the image. A big bitmap becomes a scaled JPEG copy
    in dist/img, which keeps the PDF small. The Markdown keeps the original."""
    src = BOOK / rel
    if src.suffix.lower() not in (".png", ".jpg", ".jpeg") or src.stat().st_size < min_bytes:
        return src.as_uri()
    try:
        from PIL import Image
    except ImportError:
        return src.as_uri()
    out = (DIST / "img" / rel.replace("/", "_")).with_suffix(".jpg")
    if not out.exists() or out.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src).convert("RGBA")
        flat = Image.new("RGB", im.size, "white")
        flat.paste(im, mask=im.split()[3])
        if flat.width > max_width:
            flat = flat.resize((max_width, round(flat.height * max_width / flat.width)), Image.LANCZOS)
        out.parent.mkdir(parents=True, exist_ok=True)
        flat.save(out, quality=88, optimize=True)
    return out.as_uri()


def split_footnotes(text):
    """Return (body without definitions, {id: definition markdown})."""
    body, defs = [], {}
    lines = text.split("\n")
    i = 0
    in_code = False
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            in_code = not in_code
        m = None if in_code else FN_DEF.match(line)
        if not m:
            body.append(line)
            i += 1
            continue
        fid, parts = m.group(1), [m.group(2)]
        i += 1
        # Continuation: indented lines, or a list right after a blank line.
        while i < len(lines):
            nxt = lines[i]
            if nxt.startswith("    ") or nxt.startswith("\t"):
                parts.append(nxt.strip())
                i += 1
            elif nxt.strip() == "" and i + 1 < len(lines) and lines[i + 1].startswith("- ") and parts[-1].rstrip().endswith(":"):
                parts.append("")
                i += 1
                while i < len(lines) and lines[i].startswith("- "):
                    parts.append(lines[i])
                    i += 1
            else:
                break
        defs[fid] = "\n".join(parts).strip()
    return "\n".join(body), defs


def render_chapter(path):
    slug = path.stem
    text = path.read_text()
    body, defs = split_footnotes(text)

    order = []

    def ref(m):
        fid = m.group(1)
        if fid not in defs:
            return m.group(0)
        if fid not in order:
            order.append(fid)
        n = order.index(fid) + 1
        return f'<sup class="fn-ref"><a href="#fn-{slug}-{n}">{n}</a></sup>'

    # Do not touch references inside code.
    chunks = re.split(r"(```.*?```|`[^`\n]*`)", body, flags=re.S)
    body = "".join(c if k % 2 else FN_REF.sub(ref, c) for k, c in enumerate(chunks))

    out = md.render(body)

    # Chapter title: "# 5. Title" -> label + title.
    def title(m):
        inner = m.group(1)
        t = re.match(r"(\d+)\.\s+(.*)", inner)
        if t:
            return f'<header class="chapter-head"><div class="chapter-label">Chapter {t.group(1)}</div><h1>{t.group(2)}</h1></header>'
        return f'<header class="chapter-head"><h1>{inner}</h1></header>'

    out = re.sub(r"<h1>(.*?)</h1>", title, out, count=1, flags=re.S)
    # The "Based on ..." line right under the title.
    out = re.sub(r"(</header>\s*)<p><em>(Based on .*?)</em></p>", r'\1<p class="sources">\2</p>', out, count=1, flags=re.S)
    # A paragraph that holds only an image becomes a figure. An italic line
    # right after it is its caption.
    out = re.sub(r"<p>(<img [^>]*>)</p>\s*<p><em>(.*?)</em></p>", r"<figure>\1<figcaption>\2</figcaption></figure>", out, flags=re.S)
    out = re.sub(r"<p>(<img [^>]*>)</p>", r"<figure>\1</figure>", out)

    # A GIF prints as its first frame: use the still next to it when there is one.
    def still(m):
        rel = m.group(1)
        png = rel[:-4] + ".still.png"
        return f'src="{png if (BOOK / png).exists() else rel}"'

    out = re.sub(r'src="(images/[^"]+\.gif)"', still, out)

    # Heading ids, GitHub style, so links inside a chapter work in the PDF too.
    def heading(m):
        level, inner = m.group(1), m.group(2)
        plain = re.sub(r"<[^>]+>", "", html.unescape(inner))
        hid = re.sub(r"[^\w\- ]", "", plain.lower()).strip().replace(" ", "-")
        return f'<h{level} id="{hid}">{inner}</h{level}>'

    out = re.sub(r"<h([2-4])>(.*?)</h\1>", heading, out, flags=re.S)
    # Image paths are relative to book/. Large bitmaps are scaled down for the PDF.
    out = re.sub(r'src="(images/[^"]+)"', lambda m: f'src="{pdf_image(m.group(1))}"', out)

    if order:
        items = []
        for n, fid in enumerate(order, 1):
            note = md.render(defs[fid]).strip()
            items.append(f'<li id="fn-{slug}-{n}">{note}</li>')
        out += '<section class="notes"><h2>Notes</h2><ol>' + "".join(items) + "</ol></section>"
    unused = [f for f in defs if f not in order]
    if unused:
        print(f"warning: {path.name}: footnotes never referenced: {unused}", file=sys.stderr)
    return f'<article class="chapter" id="{slug}">{out}</article>'


PARTS = {1: "Part I - The idea", 4: "Part II - Agents", 8: "Part III - People and trust",
         11: "Part IV - What agents can do", 13: "Part V - The workflow", 16: "Part VI - Shipping it"}


def chapter_title(path):
    first = path.read_text().split("\n", 1)[0].lstrip("# ").strip()
    m = re.match(r"(\d+)\.\s+(.*)", first)
    return (int(m.group(1)), m.group(2)) if m else (None, first)


def toc_html(files, pages):
    rows = []
    for p in files:
        num, title = chapter_title(p)
        if p.name.startswith("00-"):
            continue
        if num in PARTS:
            rows.append(f'<div class="toc-part">{html.escape(PARTS[num])}</div>')
        if num is None and p.name.startswith("90-"):
            rows.append('<div class="toc-part">Back matter</div>')
        label = f"{num}. " if num else ""
        page = pages.get(p.stem, "")
        rows.append(f'<a class="toc-row" href="#{p.stem}"><span>{label}{html.escape(title)}</span>'
                    f'<span class="toc-dots"></span><span>{page}</span></a>')
    return '<article class="chapter toc"><header class="chapter-head"><h1>Contents</h1></header>' + "".join(rows) + "</article>"


def cover_art():
    """The cover drawing: each small ring is a harness around a model (the dot).
    The large ring around them is the layer above."""
    import math
    cx, cy, big, ring, dot, spread = 252, 232, 178, 26, 6, 104
    units = [(cx, cy)] + [(cx + spread * math.cos(math.radians(a)), cy + spread * math.sin(math.radians(a)))
                          for a in range(-90, 270, 60)]
    links = [(0, i) for i in range(1, 7)] + [(i, i % 6 + 1) for i in range(1, 7)]
    out = [f'<svg class="cover-art" viewBox="0 0 504 470" xmlns="http://www.w3.org/2000/svg">']
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{big}" fill="none" stroke="#f4efe6" stroke-width="1.6"/>')
    for a, c in links:
        (x1, y1), (x2, y2) = units[a], units[c]
        d = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        out.append(f'<line x1="{x1 + ux * ring:.1f}" y1="{y1 + uy * ring:.1f}" x2="{x2 - ux * ring:.1f}" '
                   f'y2="{y2 - uy * ring:.1f}" stroke="#6b7280" stroke-width="1"/>')
    for i, (x, y) in enumerate(units):
        color = "#f97316" if i == 2 else "#f4efe6"
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{ring}" fill="none" stroke="{color}" stroke-width="2.2"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot}" fill="{color}"/>')
    out.append("</svg>")
    return "".join(out)


def title_html(title, subtitle, author, edition):
    return (f'<section class="cover">{cover_art()}<div class="cover-text">'
            f'<div class="tp-title">{html.escape(title)}</div>'
            f'<div class="tp-subtitle">{html.escape(subtitle)}</div>'
            f'<div class="tp-author">{html.escape(author)}</div>'
            f'<div class="tp-edition">{html.escape(edition)}</div></div></section>')


def print_pdf(html_path, pdf_path):
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not chrome:
        sys.exit("Google Chrome not found; wrote only " + str(html_path))
    r = subprocess.run(
        [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        capture_output=True, text=True, timeout=300,
    )
    if r.returncode != 0 or not pdf_path.exists():
        sys.exit("chrome failed:\n" + r.stderr[-2000:])


def start_pages(pdf_path, files):
    """Find the page on which each chapter starts (needs mutool). {} if not possible."""
    mutool = shutil.which("mutool")
    if not mutool:
        return {}
    text = subprocess.run([mutool, "draw", "-F", "txt", str(pdf_path)], capture_output=True, text=True).stdout
    pages = [" ".join(t.split()) for t in text.split("\f")]
    found = {}
    for p in files:
        num, title = chapter_title(p)
        needle = f"CHAPTER {num} {title}" if num else title
        for n, page in enumerate(pages, 1):
            if n > 2 and needle in page[:300]:
                found[p.stem] = n
                break
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="chapter number prefix, e.g. 05")
    ap.add_argument("--title", default="Beyond the Harness")
    ap.add_argument("--subtitle", default="How to design a system where people work with many agents")
    ap.add_argument("--author", default="Nil Mamano")
    ap.add_argument("--edition", default="December 2026")
    args = ap.parse_args()

    files = sorted(p for p in BOOK.glob("[0-9]*.md"))
    if args.only:
        files = [p for p in files if p.name.startswith(args.only)]
    if not files:
        sys.exit("no chapter files found")
    name = files[0].stem if args.only else "book"

    DIST.mkdir(exist_ok=True)
    chapters = {p.stem: render_chapter(p) for p in files}
    html_path = DIST / f"{name}.html"
    pdf_path = DIST / f"{name}.pdf"

    def write(pages):
        parts = []
        if not args.only:
            parts.append(title_html(args.title, args.subtitle, args.author, args.edition))
        for p in files:
            parts.append(chapters[p.stem])
            if not args.only and p.name.startswith("00-"):
                parts.append(toc_html(files, pages))
        if not args.only and not files[0].name.startswith("00-"):
            parts.insert(1, toc_html(files, pages))
        page = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f"<title>{html.escape(args.title)}</title><style>{CSS.read_text()}</style></head>"
            f"<body>{''.join(parts)}</body></html>"
        )
        html_path.write_text(page)
        print_pdf(html_path, pdf_path)

    write({})
    if not args.only:
        pages = start_pages(pdf_path, files)
        if pages:
            write(pages)  # second pass: the contents page gets its page numbers
    print(f"wrote {pdf_path} ({pdf_path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
