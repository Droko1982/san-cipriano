"""
Generate responsive variants of static/images/gallery/* for <picture>/srcset.

Run from the repo root:   python tools/optimize_images.py
Writes:  static/images/gallery/opt/<name>-<width>.<jpg|webp|avif>
         apps/core/image_manifest.json   (read by the {% picture %} template tag)

Rules (the originals are already heavily compressed, so nothing is assumed):
- Widths 480, 800, 1200 (phones at DPR ~1.75 and ~2.6) plus the original width, never wider than the original.
- The original JPEG is never modified and stays as the <img> fallback (~3-5% of browsers
  without AVIF/WebP). Resized JPEGs are only measured in memory, to compare against.
- WebP / AVIF are only offered for an image if, for EVERY width, they weigh less than a
  JPEG of that same width. Otherwise that format's files are deleted and not offered.
"""

import io
import json
import os
import sys
from pathlib import Path

from PIL import Image, ImageOps, features

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "static" / "images" / "gallery"
OUT = SRC / "opt"
MANIFEST = ROOT / "apps" / "core" / "image_manifest.json"
WIDTHS = (480, 800, 1200)
JPEG_Q, WEBP_Q, AVIF_Q = 78, 76, 52


def jpeg_bytes(img):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=JPEG_Q, optimize=True, progressive=True)
    return buf.tell()


def save(img, path, fmt):
    if fmt == "webp":
        img.save(path, "WEBP", quality=WEBP_Q, method=6)
    elif fmt == "avif":
        img.save(path, "AVIF", quality=AVIF_Q, speed=4)
    return path.stat().st_size


def used_images():
    """Gallery files referenced by templates or Python code (unused files get no variants)."""
    import re
    names = set()
    for base in (ROOT / "templates", ROOT / "apps"):
        for f in base.rglob("*"):
            if f.suffix in (".html", ".py"):
                names |= set(re.findall(r"images/gallery/([\w.-]+\.jpe?g)", f.read_text(encoding="utf-8")))
    return names


def main():
    if not features.check("webp"):
        sys.exit("Pillow without WebP support")
    avif_ok = features.check("avif")
    OUT.mkdir(exist_ok=True)
    manifest, report = {}, []
    used = used_images()
    for src in sorted(SRC.iterdir()):
        if src.suffix.lower() not in (".jpg", ".jpeg") or not src.is_file() or src.name not in used:
            continue
        orig = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        ow, oh = orig.size
        orig_size = src.stat().st_size
        stem = src.stem
        # JPEG candidates: resized widths smaller than the original + the original itself
        cands = {}  # width -> {"jpg": (url_path, bytes), ...}
        for w in WIDTHS:
            if w >= ow:
                continue
            h = round(oh * w / ow)
            img = orig.resize((w, h), Image.LANCZOS)
            entry = {"jpg": (None, min(jpeg_bytes(img), orig_size))}
            for fmt in ("webp", "avif") if avif_ok else ("webp",):
                p = OUT / f"{stem}-{w}.{fmt}"
                entry[fmt] = (f"images/gallery/opt/{p.name}", save(img, p, fmt))
            cands[w] = entry
        top = {"jpg": (f"images/gallery/{src.name}", orig_size)}
        for fmt in ("webp", "avif") if avif_ok else ("webp",):
            p = OUT / f"{stem}-{ow}.{fmt}"
            top[fmt] = (f"images/gallery/opt/{p.name}", save(orig, p, fmt))
        cands[ow] = top

        jpg_at = {w: e["jpg"][1] for w, e in cands.items()}
        info = {"width": ow, "height": oh, "fallback": f"images/gallery/{src.name}", "srcset": {}}
        for fmt in ("avif", "webp"):
            if all(fmt in e and e[fmt][1] < jpg_at[w] for w, e in cands.items()):
                info["srcset"][fmt] = [[e[fmt][0], w] for w, e in sorted(cands.items())]
            else:  # not smaller everywhere: drop those files
                for e in cands.values():
                    if fmt in e:
                        (ROOT / "static" / e[fmt][0]).unlink(missing_ok=True)
        manifest[src.name] = info
        best = {w: min([v[1] for k, v in e.items() if k in info["srcset"]] or [e["jpg"][1]]) for w, e in cands.items()}
        report.append((src.name, orig_size, ow, oh, {w: (jpg_at[w], cands[w].get("webp", (0, 0))[1],
                       cands[w].get("avif", (0, 0))[1], best[w]) for w in sorted(cands)}, sorted(info["srcset"])))

    MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True), encoding="utf-8")
    print(f"{'image':26} {'orig':>7}  per width (KB): jpeg / webp / avif -> served   formats")
    for name, osz, ow, oh, per, fmts in report:
        cells = "  ".join(f"{w}:{j//1024}/{wb//1024}/{av//1024}->{b//1024}" for w, (j, wb, av, b) in per.items())
        print(f"{name:26} {osz//1024:5}KB  {cells}   {','.join(fmts)}")


if __name__ == "__main__":
    main()
