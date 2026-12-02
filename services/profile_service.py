"""Persistent local profile photo storage and validation."""

import io
import os
import uuid
from pathlib import Path
import streamlit as st

from PIL import Image, ImageOps

from services.supabase_client import get_supabase_client
from services.config import DATA_DIR


PROFILE_DIR = DATA_DIR / "profile_photos"
PROFILE_DIR.mkdir(parents=True, exist_ok=True)
MAX_PROFILE_SIZE = 5 * 1024 * 1024
ALLOWED_PROFILE_TYPES = {"image/jpeg", "image/png", "image/webp"}
PROFILE_CROP_CANVAS_SIZE = 320


@st.cache_data(ttl=300, show_spinner=False)
def get_profile_photo_path(user_id: int):
    rows = (get_supabase_client().table("users").select("profile_photo_path")
            .eq("id", int(user_id)).limit(1).execute().data or [])
    if not rows or not rows[0].get("profile_photo_path"):
        return None
    path = Path(rows[0]["profile_photo_path"])
    return path if path.is_file() else None


def prepare_profile_photo_crop(uploaded_file):
    """Fit any source photo into a fixed square crop canvas without distortion."""
    with Image.open(io.BytesIO(uploaded_file.getvalue())) as source:
        source = ImageOps.exif_transpose(source).convert("RGBA")
    if source.width < 32 or source.height < 32:
        raise ValueError("Resolusi foto profil terlalu kecil.")

    scale = min(PROFILE_CROP_CANVAS_SIZE / source.width, PROFILE_CROP_CANVAS_SIZE / source.height)
    fitted_width = max(1, round(source.width * scale))
    fitted_height = max(1, round(source.height * scale))
    offset_x = (PROFILE_CROP_CANVAS_SIZE - fitted_width) // 2
    offset_y = (PROFILE_CROP_CANVAS_SIZE - fitted_height) // 2

    fitted = source.resize((fitted_width, fitted_height), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (PROFILE_CROP_CANVAS_SIZE, PROFILE_CROP_CANVAS_SIZE), "#E1E2DD")
    canvas.paste(fitted.convert("RGB"), (offset_x, offset_y))
    side = min(fitted_width, fitted_height)
    default_box = (offset_x, offset_x + side, offset_y, offset_y + side)
    layout = (offset_x, offset_y, fitted_width, fitted_height)
    return source, canvas, layout, default_box


def crop_profile_photo_from_box(source: Image.Image, box: dict, layout: tuple[int, int, int, int]) -> Image.Image:
    """Map a cropper selection from the fixed canvas back onto the source photo."""
    offset_x, offset_y, fitted_width, fitted_height = layout
    side = max(1, min(int(box["width"]), int(box["height"]), fitted_width, fitted_height))
    center_x = float(box["left"]) + float(box["width"]) / 2
    center_y = float(box["top"]) + float(box["height"]) / 2
    center_x = min(offset_x + fitted_width - side / 2, max(offset_x + side / 2, center_x))
    center_y = min(offset_y + fitted_height - side / 2, max(offset_y + side / 2, center_y))
    left = round(center_x - side / 2 - offset_x)
    top = round(center_y - side / 2 - offset_y)

    scale_x = fitted_width / source.width
    scale_y = fitted_height / source.height
    source_side = max(1, round(side / min(scale_x, scale_y)))
    source_side = min(source_side, source.width, source.height)
    source_left = min(source.width - source_side, max(0, round(left / scale_x)))
    source_top = min(source.height - source_side, max(0, round(top / scale_y)))
    return source.crop((source_left, source_top, source_left + source_side, source_top + source_side))


def validate_and_save_profile_photo(
    user_id: int,
    uploaded_file,
    cropped_image: Image.Image | None = None,
) -> tuple[bool, str, Path | None]:
    mime_type = getattr(uploaded_file, "type", "") or ""
    if mime_type and mime_type not in ALLOWED_PROFILE_TYPES:
        return False, "Format foto profil harus JPG, JPEG, PNG, atau WEBP.", None
    try:
        contents = uploaded_file.getvalue()
    except Exception:
        return False, "Gambar profil tidak dapat dibaca.", None

    if not contents:
        return False, "Gambar profil tidak boleh kosong.", None
    if len(contents) > MAX_PROFILE_SIZE:
        return False, "Ukuran foto profil maksimal 5 MB.", None

    try:
        with Image.open(io.BytesIO(contents)) as image:
            image.verify()
        with Image.open(io.BytesIO(contents)) as image:
            image = ImageOps.exif_transpose(image).convert("RGBA")
            if image.width < 32 or image.height < 32:
                return False, "Resolusi foto profil terlalu kecil.", None
            if cropped_image is not None:
                image = ImageOps.exif_transpose(cropped_image).convert("RGBA")
            else:
                size = min(image.width, image.height)
                left = (image.width - size) // 2
                top = (image.height - size) // 2
                image = image.crop((left, top, left + size, top + size))
            image = image.resize((256, 256), Image.Resampling.LANCZOS)

            filename = f"{int(user_id)}_{uuid.uuid4().hex}.png"
            path = PROFILE_DIR / filename
            image.save(path, "PNG", optimize=True)
    except Exception:
        return False, "File bukan gambar yang valid atau rusak.", None

    try:
        old_rows = (get_supabase_client().table("users").select("profile_photo_path")
                    .eq("id", int(user_id)).limit(1).execute().data or [])
        old_path = Path(old_rows[0]["profile_photo_path"]) if old_rows and old_rows[0].get("profile_photo_path") else None
        get_supabase_client().table("users").update({"profile_photo_path": str(path)}).eq("id", int(user_id)).execute()
        if old_path and old_path != path and old_path.parent == PROFILE_DIR:
            old_path.unlink(missing_ok=True)
    except Exception:
        try:
            path.unlink(missing_ok=True)
        except Exception:
            pass
        return False, "Foto profil gagal disimpan.", None
    
    get_profile_photo_path.clear()
    return True, "Foto profil berhasil diperbarui.", path


def remove_profile_photo(user_id: int) -> tuple[bool, str]:
    path = get_profile_photo_path(user_id)
    try:
        get_supabase_client().table("users").update({"profile_photo_path": None}).eq("id", int(user_id)).execute()
        if path and path.parent == PROFILE_DIR:
            path.unlink(missing_ok=True)
        get_profile_photo_path.clear()
        return True, "Foto profil berhasil dihapus."
    except Exception:
        return False, "Foto profil gagal dihapus."
