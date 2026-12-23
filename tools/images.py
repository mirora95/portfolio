"""Builds the web images in img/ from full-size originals.

    python tools/images.py <folder with originals> [name ...]

Every photo is cropped, converted to sRGB, stripped of EXIF/GPS data and saved
as AVIF + WebP in several widths. Prints a tiny inline placeholder per photo
(the `--ph` value used in index.html). Needs Pillow 11.3 or newer.
"""
import base64, io, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageCms, ImageFilter, ImageOps

OUT = Path(__file__).resolve().parent.parent / "img"
WIDTHS = (400, 800, 1400)
L, P = 3 / 2, 4 / 5  # landscape, portrait

# name: (original file, aspect ratio, left, top) - left/top are 0..1 of the original
PHOTOS = {
    # moments carousel, 16:10
    "europython": ("PXL_20260717_074606123.jpg", 1.6, .03, 0),
    "django-girls": ("PXL_20260314_080744579.jpg", 1.6, .03, 0),
    "dotnetconf": ("USM08223.jpg", 1.6, 0, .02),
    "gdg": ("USM09262.jpg", 1.6, 0, .04),
    "devcon": ("USM01085.jpg", 1.6, 0, .05),
    "techmakers": ("art-77.jpg", 1.6, 0, .04),
    "dev": ("art-79.jpg", 1.6, 0, .04),
    "classroom": ("20180402_120815.jpg", 1.6, 0, .1),
    # about
    "about": ("DNO09803.jpg", P, 0, .04),
    # gallery
    "g-mentoring": ("PXL_20260314_081431651.PORTRAIT.jpg", L, .06, 0),
    "g-pycharm": ("PXL_20260716_110617622.jpg", P, 0, .1),
    "g-desk": ("art-72.jpg", L, 0, 0),
    "g-devcon-smile": ("4W3A9354.JPG", P, 0, .08),
    "g-django-team": ("PXL_20260314_092853364.jpg", L, .08, 0),
    "g-krakow": ("PXL_20260716_152842476.jpg", P, 0, .15),
    "g-headphones": ("DNO07074.jpg", L, 0, 0),
    "g-teamwork": ("art-71.jpg", L, 0, 0),
    "g-pyladies": ("PXL_20260718_110241679.jpg", P, 0, .13),
    "g-devcon-hall": ("USM01098.jpg", L, 0, 0),
    "g-ictweek": ("PXL_20260923_041125562.jpg", P, 0, .12),
    "g-dotnet24": ("DNO03903.jpg", L, 0, 0),
}


def to_srgb(im):
    icc = im.info.get("icc_profile")
    im = im.convert("RGB")
    if icc:
        im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)),
                                       ImageCms.createProfile("sRGB"), outputMode="RGB")
    im.info.clear()
    return im


def build(job):
    src, name = job
    file, ratio, left, top = PHOTOS[name]
    im = to_srgb(ImageOps.exif_transpose(Image.open(Path(src) / file)))
    w, h = im.size
    cw, ch = (w, round(w / ratio)) if w / h < ratio else (round(h * ratio), h)
    x, y = min(round(left * w), w - cw), min(round(top * h), h - ch)
    im = im.crop((x, y, x + cw, y + ch))
    sizes = []
    for width in WIDTHS:
        r = im.resize((width, round(width / ratio)), Image.LANCZOS, reducing_gap=3)
        r = r.filter(ImageFilter.UnsharpMask(.6, 45, 2))
        r.save(OUT / f"{name}-{width}.avif", quality=52, speed=3)
        r.save(OUT / f"{name}-{width}.webp", quality=72, method=6)
        sizes.append((OUT / f"{name}-{width}.avif").stat().st_size // 1024)
    b = io.BytesIO()
    im.resize((16, round(16 / ratio)), Image.LANCZOS, reducing_gap=3).save(b, "WEBP", quality=70, method=6)
    return name, sizes, base64.b64encode(b.getvalue()).decode()


if __name__ == "__main__":
    names = sys.argv[2:] or list(PHOTOS)
    with ProcessPoolExecutor(6) as pool:
        for name, sizes, ph in pool.map(build, [(sys.argv[1], n) for n in names]):
            print(f"{name}\t{'/'.join(map(str, sizes))} KB avif\tdata:image/webp;base64,{ph}")
