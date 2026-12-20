"""Build a KDP-ready coloring-book interior PDF (8.5x11 in, no bleed, black ink, 300 DPI).

KDP rules applied (https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6):
  - no bleed: outside/top/bottom margins >= 0.25 in; gutter >= 0.375 in (24-150 pages), 0.5 in (151-300)
  - we use 0.6 in outside/top/bottom and 0.75 in gutter for safety
Layout: front matter, then every coloring page on a right-hand (odd) page with a blank back
so markers don't bleed through.

Usage: python build_interior.py <book_dir> "<Title>" "<Subtitle>" "<Author/Brand>"
Reads <book_dir>/raw/*.png in name order; writes <book_dir>/out/interior.pdf + cleaned pages.
"""
import sys, glob, os, datetime
from PIL import Image, ImageDraw, ImageFont, ImageOps

DPI = 300
W, H = int(8.5 * DPI), int(11 * DPI)
OUT_M, GUTTER = int(0.6 * DPI), int(0.75 * DPI)
THRESH = 140
FONT_B = r"C:\Windows\Fonts\arialbd.ttf"
FONT_R = r"C:\Windows\Fonts\arial.ttf"
FONT_NOTE = r"C:\Windows\Fonts\Gabriola.ttf"


def blank():
    return Image.new("1", (W, H), 1)


def clean(path):
    """Grayscale -> trim white border -> Lanczos upscale -> hard B&W threshold."""
    g = ImageOps.grayscale(Image.open(path))
    bbox = ImageOps.invert(g).point(lambda v: 255 if v > 40 else 0).getbbox()
    if bbox:
        g = g.crop(bbox)
    return g


def place(art, page_no):
    """Fit art inside the safe area; page_no odd = right page (gutter on left)."""
    left = GUTTER if page_no % 2 == 1 else OUT_M
    right = OUT_M if page_no % 2 == 1 else GUTTER
    bw, bh = W - left - right, H - 2 * OUT_M
    s = min(bw / art.width, bh / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    art = art.point(lambda v: 255 if v > THRESH else 0).convert("1")
    pg = blank()
    pg.paste(art, (left + (bw - art.width) // 2, OUT_M + (bh - art.height) // 2))
    return pg


def text_page(lines):
    pg = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(pg)
    y = int(H * 0.30)
    for txt, size, bold in lines:
        f = ImageFont.truetype(FONT_B if bold else FONT_R, size)
        for ln in txt.split("\n"):
            tw = d.textlength(ln, font=f)
            d.text(((W - tw) / 2, y), ln, font=f, fill=0)
            y += int(size * 1.35)
        y += int(size * 0.6)
    return pg.point(lambda v: 255 if v > 128 else 0).convert("1")


def note_page():
    """Last page on every book: the author note (author_note.txt next to this script) in a soft script font."""
    paras = open(os.path.join(os.path.dirname(__file__), "author_note.txt"), encoding="utf-8").read().strip().split("\n\n")
    pg = Image.new("L", (W, H), 255)
    d = ImageDraw.Draw(pg)
    fh, fb = ImageFont.truetype(FONT_NOTE, 130), ImageFont.truetype(FONT_NOTE, 72)
    tw = d.textlength(paras[0], font=fh)
    d.text(((W - tw) / 2, int(1.3 * DPI)), paras[0], font=fh, fill=0)
    y, left, maxw = int(2.4 * DPI), GUTTER + int(0.4 * DPI), W - GUTTER - OUT_M - int(0.8 * DPI)
    for para in paras[1:]:
        line = ""
        for w in para.replace("\n", " \n ").split(" "):
            if w == "\n" or (line and d.textlength(line + " " + w, font=fb) > maxw):
                d.text((left, y), line, font=fb, fill=0); y += 95; line = "" if w == "\n" else w
            else:
                line = (line + " " + w).strip()
        d.text((left, y), line, font=fb, fill=0); y += 150
    assert y < H - OUT_M, "note overflows page"
    return pg.point(lambda v: 255 if v > 128 else 0).convert("1")


def main():
    book, title, subtitle, brand = sys.argv[1:5]
    files = sorted(glob.glob(os.path.join(book, "raw", "*.png")))
    out = os.path.join(book, "out")
    os.makedirs(out, exist_ok=True)
    year = datetime.date.today().year
    pages = [
        text_page([(title, 110, True), (subtitle, 55, False), (brand, 50, False)]),
        blank(),
        text_page([("This Book Belongs To:", 100, True), ("\n\n______________________________", 70, False)]),
        blank(),
        text_page([(f"Copyright \u00a9 {year} {brand}", 45, False),
                   ("All rights reserved. No part of this book may be reproduced\n"
                    "without written permission from the publisher.\n\n"
                    "Tip: place a sheet of paper behind each page\nwhen using markers.", 38, False)]),
        blank(),
    ]
    for f in files:
        pages.append(place(clean(f), len(pages) + 1))   # odd page number -> right page
        pages.append(blank())
    if len(pages) % 2:
        pages.append(blank())
    pages += [note_page(), blank()]
    pdf = os.path.join(out, "interior.pdf")
    pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=DPI)
    print(f"{len(files)} coloring pages -> {len(pages)} PDF pages -> {pdf} ({os.path.getsize(pdf)//1024} KB)")


if __name__ == "__main__":
    main()
