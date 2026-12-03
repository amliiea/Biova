"""Centralized access to BIOVA's bundled transparent PNG icons."""

import base64
import html
import io
from functools import lru_cache
from pathlib import Path
from collections import deque

import streamlit as st
import logging
import numpy as np
from PIL import Image


_ICON_DIR = Path(__file__).resolve().parent.parent / "icon"
_LOGGER = logging.getLogger("biova.icons")

ANIMAL_ICONS = {
    "mamalia": "icon_mamalia.png",
    "aves": "icon_aves.png",
    "reptilia": "icon_reptilia.png",
    "amfibi": "icon_amfibi.png",
    "pisces": "icon_pisces.png",
    "invertebrata": "icon_invertebrata.png",
}

ANIMAL_CLASS_ICONS = ANIMAL_ICONS

ANIMAL_CLASS_ICONS = {
    "mamalia": "icon_mamalia.png",
    "aves": "icon_aves.png",
    "reptilia": "icon_reptilia.png",
    "reptil": "icon_reptilia.png",
    "amfibi": "icon_amfibi.png",
    "pisces": "icon_pisces.png",
    "invertebrata": "icon_invertebrata.png",
}


def normalize_animal_class(class_name: str) -> str:
    """Normalize presentation-only animal class names without changing model labels."""
    normalized = (class_name or "").strip().lower()
    normalized = normalized.replace("kelas:", "").replace("class:", "").strip()
    normalized = normalized.split("(")[0].strip()
    for alias in ("reptilia", "reptil", "mamalia", "aves", "amfibi", "pisces", "invertebrata"):
        if normalized.startswith(alias):
            return alias
    return normalized


def get_animal_class_icon(class_name: str):
    """Return the bundled icon name and normalized class for a UI animal class."""
    normalized = normalize_animal_class(class_name)
    icon_name = ANIMAL_CLASS_ICONS.get(normalized)
    if icon_name:
        return icon_name, normalized
    if normalized:
        _LOGGER.warning("Animal icon class not recognized: %s", class_name)
    return "icon_pengguna.png" if (_ICON_DIR / "icon_pengguna.png").is_file() else "tumbuhan", normalized


PLANT_TOPIC_ICONS = {
    "biji_keping": "icon_bijikeping.png",
    "sistem_perakaran": "icon_sistemperakaran.png",
    "tulang_daun": "icon_strukturtulangdaun.png",
    "batang_kambium": "icon_batangkambium.png",
    "struktur_bunga": "icon_strukturbunga.png",
    "biji": "icon_bijikeping.png",
    "keping": "icon_bijikeping.png",
    "akar": "icon_sistemperakaran.png",
    "perakaran": "icon_sistemperakaran.png",
    "daun": "icon_strukturtulangdaun.png",
    "tulang": "icon_strukturtulangdaun.png",
    "batang": "icon_batangkambium.png",
    "kambium": "icon_batangkambium.png",
    "bunga": "icon_strukturbunga.png",
}


def get_plant_topic_icon(topic_name: str) -> str:
    normalized = (topic_name or "").strip().lower()
    normalized = normalized.replace("-", "_").replace(" ", "_")
    if normalized in PLANT_TOPIC_ICONS:
        return PLANT_TOPIC_ICONS[normalized]
    for key, icon_name in PLANT_TOPIC_ICONS.items():
        if key in normalized:
            return icon_name
    return "tumbuhan"


@lru_cache(maxsize=64)
def _resolve_icon(filename: str):
    path = (_ICON_DIR / filename).resolve()
    if path.parent != _ICON_DIR.resolve() or not path.is_file():
        return None
    return path


def _filename(name: str) -> str:
    filename = name if name.lower().endswith(".png") else f"icon_{name}.png"
    return Path(filename).name


def get_icon_path(name: str):
    """Return the absolute path for a bundled icon, or None when unavailable."""
    return _resolve_icon(_filename(name))


_ICON_MAX_SIZE = 384


@lru_cache(maxsize=64)
def _read_icon_data(filename: str, remove_bg: bool = False, max_size: int = _ICON_MAX_SIZE):
    path = get_icon_path(filename)
    if path is None:
        return None

    data = path.read_bytes()

    # Icons are displayed at most ~170px wide, but some source files are huge
    # (e.g. tumbuhan.png is 12 MB). Downscale before embedding as base64 so the
    # page payload stays small and background removal stays fast.
    img = None
    try:
        img = Image.open(io.BytesIO(data)).convert("RGBA")
        if max(img.size) > max_size:
            img.thumbnail((max_size, max_size), Image.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="PNG", optimize=True)
            data = buf.getvalue()
    except Exception:
        img = None

    if remove_bg and img is not None:
        try:
            arr = np.array(img)

            rgb = arr[..., :3].astype(np.int32)
            h, w = rgb.shape[:2]

            # Infer likely background colors from corner patches, then remove
            # only pixels connected to the border (prevents deleting interior
            # highlights like fur spots).
            sample = max(6, min(h, w) // 25)
            corners = np.concatenate(
                [
                    rgb[:sample, :sample].reshape(-1, 3),
                    rgb[:sample, -sample:].reshape(-1, 3),
                    rgb[-sample:, :sample].reshape(-1, 3),
                    rgb[-sample:, -sample:].reshape(-1, 3),
                ],
                axis=0,
            )

            # Quantize to reduce noise and pick the most common corner colors.
            quant = (corners // 8) * 8
            colors, counts = np.unique(quant, axis=0, return_counts=True)
            top = colors[np.argsort(-counts)][:4]
            if top.size == 0:
                top = np.array([[255, 255, 255]], dtype=np.int16)

            tol = 32
            dist = None
            for c in top:
                d = np.sqrt(((rgb - c) ** 2).sum(axis=2))
                dist = d if dist is None else np.minimum(dist, d)
            bg_like = dist <= tol

            visited = np.zeros((h, w), dtype=bool)
            q: deque[tuple[int, int]] = deque()
            for x in range(w):
                if bg_like[0, x]:
                    q.append((0, x))
                if bg_like[h - 1, x]:
                    q.append((h - 1, x))
            for y in range(h):
                if bg_like[y, 0]:
                    q.append((y, 0))
                if bg_like[y, w - 1]:
                    q.append((y, w - 1))

            while q:
                y, x = q.popleft()
                if visited[y, x] or not bg_like[y, x]:
                    continue
                visited[y, x] = True
                if y > 0:
                    q.append((y - 1, x))
                if y + 1 < h:
                    q.append((y + 1, x))
                if x > 0:
                    q.append((y, x - 1))
                if x + 1 < w:
                    q.append((y, x + 1))

            arr[..., 3][visited] = 0
            out = Image.fromarray(arr, mode="RGBA")
            buf = io.BytesIO()
            out.save(buf, format="PNG")
            data = buf.getvalue()
        except Exception:
            # If processing fails, fall back to the original bytes.
            pass

    return base64.b64encode(_compact_png(data)).decode("ascii")


def _compact_png(data: bytes) -> bytes:
    """Shrink large PNGs with a 256-colour palette (visually identical for
    these illustrations, ~5-9x smaller), so every page sends far less data."""
    if len(data) < 4 * 1024:
        return data
    try:
        img = Image.open(io.BytesIO(data))
        img = img.convert("RGBA").quantize(
            colors=256,
            method=Image.Quantize.FASTOCTREE,
            dither=Image.Dither.NONE,
        )
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        smaller = buf.getvalue()
        return smaller if len(smaller) < len(data) else data
    except Exception:
        return data


def get_icon_base64(name: str, *, remove_bg: bool = False):
    """Return a cached base64-encoded PNG, or None when the icon is missing."""
    return _read_icon_data(_filename(name), remove_bg)


def render_icon(
    name: str,
    size: int = 24,
    css_class: str = "",
    alt: str = "",
    *,
    as_html: bool = True,
    remove_bg: bool = False,
):
    """Render a bundled icon as HTML or with Streamlit's native image renderer.

    HTML mode returns an <img> tag using an embedded data URI. Streamlit mode
    displays the local asset directly. Missing files render an accessible,
    non-broken fallback instead of a broken image.
    """
    size = max(1, int(size))
    classes = " ".join(
        part for part in ("biova-icon", css_class.strip()) if part
    )
    safe_classes = html.escape(classes, quote=True)
    safe_alt = html.escape(alt or name.replace("_", " "), quote=True)
    path = get_icon_path(name)

    if as_html:
        if path is None:
            return (
                f'<span class="biova-icon-fallback {safe_classes}" role="img" '
                f'aria-label="{safe_alt}" style="width:{size}px;height:{size}px">'
                f"{html.escape((alt or name)[:1])}</span>"
            )
        # Small UI icons (e.g. stars in every leaderboard row) only need a
        # small bitmap; big illustrations keep the default resolution.
        target = max(96, size * 4) if size <= 48 else _ICON_MAX_SIZE
        data = _read_icon_data(_filename(name), remove_bg, target)
        if data is None:
            return (
                f'<span class="biova-icon-fallback {safe_classes}" role="img" '
                f'aria-label="{safe_alt}" style="width:{size}px;height:{size}px">'
                f"{html.escape((alt or name)[:1])}</span>"
            )
        return (
            f'<img class="{safe_classes}" src="data:image/png;base64,{data}" '
            f'alt="{safe_alt}" width="{size}" height="{size}" '
            'style="object-fit:contain;vertical-align:middle" />'
        )

    if path is None:
        st.markdown(render_icon(name, size, css_class, alt, as_html=True), unsafe_allow_html=True)
    else:
        st.image(str(path), width=size, caption=alt or None)
    return None
