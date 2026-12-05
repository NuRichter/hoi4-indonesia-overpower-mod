"""The president's face and name, both taken from one photo in the president/ folder.

The file name is the name. Drop "Budi Santoso.jpg" into president/ and run this script (or double-click
president/Apply President Photo.bat): the president is now called Budi Santoso, the first word (Budi) is used
where the story says "Pasukan ..." or "Senat Memilih ...", and the photo becomes both in-game pictures:

    Perang2029/gfx/leaders/INS/p29_president.dds                    156 x 210, leader portrait
    Perang2029/gfx/interface/ministers/INS/p29_president_small.dds  65 x 67, small icon
    Perang2029/localisation/english/p29_president_l_english.yml     P29_PRESIDENT, P29_PRESIDENT_SHORT, INS_president

Every text in the mod refers to $P29_PRESIDENT$ or $P29_PRESIDENT_SHORT$, so nothing else needs rebuilding.
With no photo in the folder the neutral silhouette (president/placeholder.png) and DEFAULT_NAME are used.

Your photo and name stay on your PC. The folder is gitignored, and once a personal photo is applied the three
generated files are marked skip-worktree, so a stray `git add -A` cannot publish them.

Usage:
    python tools/p29/president.py                 use the photo in president/ (the newest, if there are several)
    python tools/p29/president.py "Some Name.jpg" use this exact file
    python tools/p29/president.py --reset         go back to the silhouette and the default name
    python tools/p29/president.py --placeholder   redraw president/placeholder.png (art source)
"""
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ddsutil import save_dds  # noqa: E402
from p29.paths import MOD, PRESIDENT, ROOT  # noqa: E402

DEFAULT_NAME = "Arya Wiratama"
PORTRAIT = os.path.join(MOD, "gfx", "leaders", "INS", "p29_president.dds")
SMALL = os.path.join(MOD, "gfx", "interface", "ministers", "INS", "p29_president_small.dds")
LOC = os.path.join(MOD, "localisation", "english", "p29_president_l_english.yml")
PLACEHOLDER = os.path.join(PRESIDENT, "placeholder.png")
PHOTO_TYPES = (".jpg", ".jpeg", ".png", ".webp")
PORTRAIT_SIZE = (156, 210)
SMALL_SIZE = (65, 67)


def draw_placeholder(path=PLACEHOLDER):
    """A calm, neutral bust in a dark suit with a red and white lapel pin. Drawn at 4x, then scaled down."""
    k = 4
    w, h = PORTRAIT_SIZE[0] * k, PORTRAIT_SIZE[1] * k
    img = Image.new("RGB", (w, h))
    top, bottom = (47, 61, 78), (20, 27, 36)
    px = ImageDraw.Draw(img)
    for y in range(h):
        t = y / (h - 1)
        px.line([(0, y), (w, y)], fill=tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))

    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse([w * 0.12, h * 0.05, w * 0.88, h * 0.62], fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(60 * k / 4))
    img = Image.composite(Image.new("RGB", (w, h), (88, 104, 122)), img, glow)

    bust = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(bust)
    cx = w / 2
    d.ellipse([cx - 31 * k, 38 * k, cx + 31 * k, 114 * k], fill=255)                 # head
    d.rectangle([cx - 15 * k, 100 * k, cx + 15 * k, 136 * k], fill=255)             # neck
    d.ellipse([cx - 92 * k, 128 * k, cx + 92 * k, 300 * k], fill=255)               # shoulders
    bust = bust.filter(ImageFilter.GaussianBlur(1.2 * k))
    img = Image.composite(Image.new("RGB", (w, h), (13, 18, 24)), img, bust)

    rim = bust.filter(ImageFilter.GaussianBlur(5 * k)).point(lambda v: 255 - v)
    rim = Image.composite(rim, Image.new("L", (w, h), 0), bust).point(lambda v: min(255, v * 2))
    img = Image.composite(Image.new("RGB", (w, h), (70, 86, 104)), img, rim.point(lambda v: v // 3))

    d = ImageDraw.Draw(img)
    shirt = [(cx - 15 * k, 134 * k), (cx + 15 * k, 134 * k), (cx, 172 * k)]
    d.polygon(shirt, fill=(214, 218, 222))
    d.polygon([(cx - 4 * k, 138 * k), (cx + 4 * k, 138 * k), (cx + 6 * k, 168 * k), (cx, 176 * k),
               (cx - 6 * k, 168 * k)], fill=(122, 22, 30))                               # tie
    for side in (-1, 1):
        d.polygon([(cx + side * 15 * k, 134 * k), (cx + side * 44 * k, 150 * k), (cx + side * 8 * k, 196 * k),
                   (cx + side * 2 * k, 176 * k)], fill=(24, 31, 40))                     # lapels
    pin = (cx - 34 * k, 160 * k)
    d.rectangle([pin[0], pin[1], pin[0] + 9 * k, pin[1] + 3 * k], fill=(206, 17, 38))
    d.rectangle([pin[0], pin[1] + 3 * k, pin[0] + 9 * k, pin[1] + 6 * k], fill=(240, 240, 240))

    img = img.resize(PORTRAIT_SIZE, Image.LANCZOS)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)
    return path


def added_at(path):
    """When the file landed in the folder. On Windows a copied photo keeps its old modified time but gets a fresh
    creation time, so the later of the two is the honest answer."""
    st = os.stat(path)
    return max(st.st_mtime, getattr(st, "st_birthtime", st.st_ctime))


def find_photo():
    if not os.path.isdir(PRESIDENT):
        return None
    photos = [os.path.join(PRESIDENT, f) for f in os.listdir(PRESIDENT)
              if f.lower().endswith(PHOTO_TYPES) and f != os.path.basename(PLACEHOLDER)]
    return max(photos, key=added_at) if photos else None


def name_from(path):
    """'Budi Santoso.jpg' -> 'Budi Santoso'. Underscores and dots count as spaces; quotes are dropped."""
    stem = os.path.splitext(os.path.basename(path))[0]
    name = re.sub(r"[_.]+", " ", stem).replace('"', "").strip()
    return re.sub(r"\s+", " ", name) or DEFAULT_NAME


def fit(img, size, focus_y):
    """Crop to the target shape around a point a little above the middle (where faces usually are)."""
    return ImageOps.fit(img, size, Image.LANCZOS, centering=(0.5, focus_y))


def write_pictures(source):
    img = ImageOps.exif_transpose(Image.open(source)).convert("RGB")
    for pic, path in ((fit(img, PORTRAIT_SIZE, 0.35), PORTRAIT), (fit(img, SMALL_SIZE, 0.30), SMALL)):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        save_dds(pic, path)


def write_name(name):
    short = name.split(" ")[0]
    text = ("l_english:\n"
            "# Written by tools/p29/president.py from the photo's file name in president/. Do not edit by hand.\n"
            f' P29_PRESIDENT: "{name}"\n'
            f' P29_PRESIDENT_SHORT: "{short}"\n'
            f' INS_president: "{name}"\n')
    with open(LOC, "w", encoding="utf-8-sig") as f:   # platform newlines, like every other generator
        f.write(text)
    return short


def git(*args):
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).returncode == 0
    except OSError:
        return False


def protect(personal):
    """Keep a personal photo and name out of commits; hand the defaults back to git when resetting."""
    rel = [os.path.relpath(p, ROOT).replace(os.sep, "/") for p in (PORTRAIT, SMALL, LOC)]
    git("update-index", "--skip-worktree" if personal else "--no-skip-worktree", *rel)


def main(argv):
    if "--placeholder" in argv:
        print("placeholder drawn:", os.path.relpath(draw_placeholder(), ROOT))
        return
    if not os.path.exists(PLACEHOLDER):
        draw_placeholder()
    args = [a for a in argv if not a.startswith("--")]
    photo = None if "--reset" in argv else (args[0] if args else find_photo())
    if photo and not os.path.exists(photo):
        sys.exit(f"photo not found: {photo}")
    name = name_from(photo) if photo else DEFAULT_NAME
    write_pictures(photo or PLACEHOLDER)
    short = write_name(name)
    protect(personal=bool(photo))
    print(f"president: {name} (short: {short}) | portrait from "
          f"{os.path.basename(photo) if photo else 'the placeholder silhouette'}")


if __name__ == "__main__":
    main(sys.argv[1:])
