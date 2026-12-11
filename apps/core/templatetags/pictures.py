"""
{% picture %} ... {% endpicture %}

Wraps rendered HTML and upgrades every <img> that points at a gallery JPEG listed in
apps/core/image_manifest.json (built by tools/optimize_images.py):

    <img src="/static/images/gallery/x.jpg" alt="..." class="...">
 -> <picture style="display:contents">
      <source type="image/avif" srcset="... 480w, ... 960w" sizes="...">
      <source type="image/webp" srcset="..." sizes="...">
      <img src="/static/images/gallery/x.jpg" alt="..." class="..." width=".." height=".."
           loading="lazy" decoding="async">
    </picture>

- The original JPEG stays as src (fallback for browsers without AVIF/WebP).
- display:contents keeps the layout identical: the <img> still behaves as a direct child.
- An <img> with fetchpriority="high" (hero) is not lazy-loaded.
- sizes: the <img>'s own sizes="..." attribute if it has one, else DEFAULT_SIZES.
- Images not in the manifest (DB uploads, external URLs) are left untouched.
"""

import json
import re
from functools import lru_cache
from pathlib import Path

from django import template
from django.templatetags.static import static
from django.utils.safestring import mark_safe

register = template.Library()

MANIFEST = Path(__file__).resolve().parent.parent / "image_manifest.json"
DEFAULT_SIZES = "(min-width: 1024px) 50vw, 100vw"

IMG_RE = re.compile(r"<img\b[^>]*>", re.S)
SRC_RE = re.compile(r'\ssrc="([^"]+)"')
SIZES_RE = re.compile(r'\ssizes="([^"]+)"')
# images/gallery/<name>.jpg, optionally with a ManifestStaticFilesStorage hash
NAME_RE = re.compile(r"images/gallery/([\w-]+?)(?:\.[0-9a-f]{12})?\.(jpe?g)$")


@lru_cache(maxsize=1)
def _manifest():
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {}


def _srcset(entries):
    return ", ".join(f"{static(path)} {width}w" for path, width in entries)


def picture_sources(name, sizes):
    """<source> tags for a gallery file name (e.g. 'rio-selva.jpg'); '' if unknown."""
    info = _manifest().get(name)
    if not info:
        return ""
    return "".join(
        f'<source type="image/{fmt}" srcset="{_srcset(info["srcset"][fmt])}" sizes="{sizes}">'
        for fmt in ("avif", "webp")
        if fmt in info["srcset"]
    )


def _upgrade(match):
    tag = match.group(0)
    src = SRC_RE.search(tag)
    if not src or "<picture" in tag:
        return tag
    name = NAME_RE.search(src.group(1).split("?")[0])
    info = _manifest().get(f"{name.group(1)}.{name.group(2)}") if name else None
    if not info:
        return tag

    sizes_attr = SIZES_RE.search(tag)
    sizes = sizes_attr.group(1) if sizes_attr else DEFAULT_SIZES
    extra = []
    if " width=" not in tag:
        extra.append(f'width="{info["width"]}" height="{info["height"]}"')
    high = 'fetchpriority="high"' in tag
    if " loading=" not in tag and not high:
        extra.append('loading="lazy"')
    if " decoding=" not in tag and not high:
        extra.append('decoding="async"')
    body = tag[:-1].rstrip().rstrip("/").rstrip()
    img = f"{body} {' '.join(extra)}>" if extra else f"{body}>"
    sources = picture_sources(f"{name.group(1)}.{name.group(2)}", sizes)
    return f'<picture style="display:contents">{sources}{img}</picture>'


def upgrade_images(html):
    return IMG_RE.sub(_upgrade, html)


class PictureNode(template.Node):
    def __init__(self, nodelist):
        self.nodelist = nodelist

    def render(self, context):
        return mark_safe(upgrade_images(self.nodelist.render(context)))


@register.tag
def picture(parser, token):
    nodelist = parser.parse(("endpicture",))
    parser.delete_first_token()
    return PictureNode(nodelist)


@register.simple_tag
def hero_preload(path, sizes="100vw"):
    """<link rel=preload> for the LCP image, using its best format's srcset."""
    name = path.rsplit("/", 1)[-1]
    info = _manifest().get(name)
    if not info:
        return mark_safe(f'<link rel="preload" as="image" href="{static(path)}" fetchpriority="high">')
    fmt = "avif" if "avif" in info["srcset"] else ("webp" if "webp" in info["srcset"] else None)
    if not fmt:
        return mark_safe(f'<link rel="preload" as="image" href="{static(path)}" fetchpriority="high">')
    return mark_safe(
        f'<link rel="preload" as="image" type="image/{fmt}" imagesrcset="{_srcset(info["srcset"][fmt])}" '
        f'imagesizes="{sizes}" fetchpriority="high">'
    )
