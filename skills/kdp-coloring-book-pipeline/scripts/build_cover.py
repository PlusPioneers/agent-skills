"""Build a KDP paperback wraparound cover PDF.

KDP formula (https://kdp.amazon.com/en_US/help/topic/G201953020):
  width  = 0.125 bleed + trim W + spine + trim W + 0.125 bleed
  height = 0.125 + trim H + 0.125
  spine  = page_count x 0.002252 in (white paper, black ink)
Keep text >= 0.25 in inside trim; leave the back-cover barcode box (2 x 1.2 in, bottom right) empty.
Spine text only if page_count > 79, with >= 0.0625 in clearance each side.

Usage: python build_cover.py <book_dir> <page_count> "<Title>" "<Subtitle>" "<Brand>" "<back blurb>"
Needs <book_dir>/cover/front_art.png and <book_dir>/raw/*.png (sample pages for the back).
"""
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

DPI = 300
TW, TH, BL = 8.5, 11.0, 0.125
FB, FR = r"C:\Windows\Fonts\arialbd.ttf", r"C:\Windows\Fonts\arial.ttf"


def px(i):
    return int(round(i * DPI))


def fit_font(d, text, path, max_w, size):
    while size > 10:
        f = ImageFont.truetype(path, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(path, size)


def outlined(d, xy, text, font, fill, stroke, sw):
    d.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke)


def main():
    book, pages, title, subtitle, brand, blurb = sys.argv[1], int(sys.argv[2]), *sys.argv[3:7]
    spine = pages * 0.002252
    W, H = px(BL * 2 + TW * 2 + spine), px(TH + BL * 2)
    cv = Image.new("RGB", (W, H), (190, 232, 245))
    d = ImageDraw.Draw(cv)
    front_x = px(BL + TW + spine)

    # front: art scaled to cover front panel + bleed (cover-crop)
    art = Image.open(os.path.join(book, "cover", "front_art.png")).convert("RGB")
    fw, fh = W - front_x, H
    s = max(fw / art.width, fh / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    art = art.crop(((art.width - fw) // 2, (art.height - fh) // 2, (art.width - fw) // 2 + fw, (art.height - fh) // 2 + fh))
    cv.paste(art, (front_x, 0))
    safe_l, safe_r = front_x + px(0.375), W - px(BL + 0.375)
    mw = safe_r - safe_l
    y = px(BL + 0.6)
    palette = [(255, 82, 82), (255, 176, 32), (255, 222, 40), (76, 200, 90), (60, 160, 255), (170, 100, 255)]
    for line, size, path, sw in [(title.upper(), 300, FB, 20), (subtitle, 110, FB, 8)]:
        for part in line.split("\n"):
            f = fit_font(d, part, path, mw, size)
            x = safe_l + (mw - d.textlength(part, font=f)) / 2
            if size > 200:  # big title: one bright color per letter, thick dark outline (bestseller-style lettering)
                for i, ch in enumerate(part):
                    outlined(d, (x, y), ch, f, palette[i % len(palette)], (40, 30, 60), sw)
                    x += d.textlength(ch, font=f)
            else:
                outlined(d, (x, y), part, f, (60, 40, 30), (255, 255, 255), sw)
            y += int(f.size * 1.15)
    fb = ImageFont.truetype(FB, 70)
    tw = d.textlength(brand, font=fb)
    outlined(d, (safe_l + (mw - tw) / 2, H - px(BL + 0.5) - 70), brand, fb, (255, 255, 255), (60, 40, 30), 6)

    # back: soft panel, 4 sample pages, blurb, empty barcode zone
    back_l, back_r = px(BL), px(BL + TW)
    pad = px(0.5)
    samples = sorted(glob.glob(os.path.join(book, "raw", "*.png")))
    picks = [samples[i] for i in (2, 9, 20, 33) if i < len(samples)]
    cell_w = px(2.55)
    cell_h = int(cell_w * 4 / 3)
    grid_l = back_l + (back_r - back_l - (cell_w * 2 + px(0.3))) // 2
    for i, p in enumerate(picks):
        im = Image.open(p).convert("RGB").resize((cell_w, cell_h), Image.LANCZOS)
        x = grid_l + (i % 2) * (cell_w + px(0.3))
        yy = px(BL + 0.6) + (i // 2) * (cell_h + px(0.3))
        cv.paste(Image.new("RGB", (cell_w + 24, cell_h + 24), (90, 55, 35)), (x - 12, yy - 12))
        cv.paste(im, (x, yy))
    ty = px(BL + 0.6) + 2 * (cell_h + px(0.3)) + px(0.1)
    fr = ImageFont.truetype(FB, 58)
    words, line = blurb.split(), ""
    max_text_w = back_r - back_l - pad * 2
    for w in words + [None]:
        test = (line + " " + w).strip() if w else None
        if w and d.textlength(test, font=fr) <= max_text_w:
            line = test
            continue
        d.text((back_l + pad, ty), line, font=fr, fill=(60, 40, 30))
        ty += 78
        line = w or ""
    bar_box = (back_r - px(0.25 + 2.0), H - px(BL + 0.25 + 1.2), back_r - px(0.25), H - px(BL + 0.25))
    if ty > bar_box[1] - 20:
        print("WARNING: blurb overlaps barcode area")

    # spine
    if pages > 79:
        sp_l = px(BL + TW)
        fs = ImageFont.truetype(FB, max(20, int(px(spine) - px(0.0625) * 2) - 6))
        txt = f"{title.replace(chr(10), ' ')}  \u2022  {brand}"
        tl = Image.new("RGBA", (int(d.textlength(txt, font=fs)) + 10, fs.size + 10), (0, 0, 0, 0))
        ImageDraw.Draw(tl).text((5, 0), txt, font=fs, fill=(60, 40, 30))
        tl = tl.rotate(-90, expand=True)
        cv.paste(tl, (sp_l + (px(spine) - tl.width) // 2, (H - tl.height) // 2), tl)

    out = os.path.join(book, "out")
    cv.save(os.path.join(out, "cover.pdf"), resolution=DPI)
    cv.resize((W // 6, H // 6)).save(os.path.join(out, "cover_preview.jpg"))
    print(f"cover {W/DPI:.3f} x {H/DPI:.3f} in, spine {spine:.4f} in -> {out}/cover.pdf")


if __name__ == "__main__":
    main()
