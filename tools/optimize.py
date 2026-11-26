"""Build responsive WebP variants and rewrite <img> tags with srcset, sizes and dimensions.

Usage: python3 tools/optimize.py      (run from the repository root; safe to re-run)
"""
import os, re, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "images")
WIDTHS = (800, 1600)
PAGES = ["index.html", "stay.html", "play.html", "celebrations.html", "guide.html"]

dims = {}
for path in sorted(glob.glob(os.path.join(IMG, "*.jp*g"))):
    name = os.path.basename(path)
    stem = os.path.splitext(name)[0]
    im = Image.open(path).convert("RGB")
    dims[name] = im.size
    for w in WIDTHS:
        out = os.path.join(IMG, "%s-%d.webp" % (stem, w))
        if os.path.exists(out):
            continue
        tw = min(w, im.width)
        th = round(im.height * tw / im.width)
        im.resize((tw, th), Image.LANCZOS).save(out, "WEBP", quality=78, method=6)


def variants(name):
    stem = os.path.splitext(name)[0]
    return "images/%s-800.webp 800w, images/%s-1600.webp 1600w" % (stem, stem)


def sizes_for(html, pos, tag):
    before = html[max(0, pos - 400):pos]
    if "fetchpriority" in tag or 'class="media"><img' in html[max(0, pos - 20):pos + 5] and "cta-band" in before:
        return "100vw"
    if "cta-band" in before[-260:] or 'class="hero' in before[-260:]:
        return "100vw"
    last_a = before.rfind("<a ")
    if "data-gallery" in html[max(0, pos - 6000):pos] and last_a != -1 and "</div>" not in before[last_a:]:
        a = before[last_a:]
        if 'class="big"' in a or 'class="wide"' in a:
            return "(max-width:840px) 100vw, 50vw"
        return "(max-width:840px) 50vw, 25vw"
    if '<article class="card' in before[-200:]:
        return "(max-width:560px) 100vw, (max-width:1000px) 50vw, 33vw"
    return "(max-width:840px) 100vw, 50vw"


IMG_RE = re.compile(r'<img\b[^>]*\bsrc="images/([^"]+\.jpe?g)"[^>]*>')
SRC_RE = re.compile(r'<source\b[^>]*\bsrcset="images/([^"]+\.jpe?g)"[^>]*>')
HREF_RE = re.compile(r'(<a\b[^>]*\bhref=")images/([^"]+)\.jpe?g(")')

for page in PAGES:
    p = os.path.join(ROOT, page)
    html = open(p, encoding="utf-8").read()

    def fix_img(m):
        tag, name = m.group(0), m.group(1)
        if "srcset=" in tag or name not in dims:
            return tag
        w, h = dims[name]
        extra = ' srcset="%s" sizes="%s" width="%d" height="%d"' % (variants(name), sizes_for(html, m.start(), tag), w, h)
        if "decoding=" not in tag and "fetchpriority" not in tag:
            extra += ' decoding="async"'
        return tag[:-1] + extra + ">"

    def fix_source(m):
        tag, name = m.group(0), m.group(1)
        if name not in dims or ".webp" in tag:
            return tag
        return tag.replace('srcset="images/%s"' % name, 'type="image/webp" srcset="%s" sizes="100vw"' % variants(name))

    html = IMG_RE.sub(fix_img, html)
    html = SRC_RE.sub(fix_source, html)
    html = HREF_RE.sub(lambda m: m.group(1) + "images/" + m.group(2) + "-1600.webp" + m.group(3), html)
    open(p, "w", encoding="utf-8").write(html)
    print(page, "ok")

total_jpg = sum(os.path.getsize(f) for f in glob.glob(os.path.join(IMG, "*.jp*g")))
total_800 = sum(os.path.getsize(f) for f in glob.glob(os.path.join(IMG, "*-800.webp")))
total_1600 = sum(os.path.getsize(f) for f in glob.glob(os.path.join(IMG, "*-1600.webp")))
print("jpg %.1f MB | webp 1600 %.1f MB | webp 800 %.1f MB" % (total_jpg / 1e6, total_1600 / 1e6, total_800 / 1e6))
