"""Supabase Storage profile photo management and validation."""

import base64
import io
from pathlib import Path
from typing import Optional

import requests

import streamlit as st
from PIL import Image, ImageOps

from services.supabase_client import get_supabase_client


PROFILE_BUCKET = "profile-photos"
MAX_PROFILE_SIZE = 5 * 1024 * 1024
ALLOWED_PROFILE_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
}
PROFILE_CROP_CANVAS_SIZE = 320


# =========================================================
# GET PROFILE PHOTO
# =========================================================

@st.cache_data(ttl=300, show_spinner=False)
def get_profile_photo_path(user_id: int) -> Optional[Path]:
    """Ambil foto profil sebagai file lokal agar aman dipakai UI."""

    try:
        supabase = get_supabase_client()

        rows = (
            supabase.table("users")
            .select("profile_photo_path")
            .eq("id", int(user_id))
            .limit(1)
            .execute()
            .data
            or []
        )

        if not rows:
            return None

        storage_path = rows[0].get("profile_photo_path")
        if not storage_path:
            return None

        # Backward-compatibility: jika DB menyimpan path lokal.
        try:
            local_path = Path(str(storage_path))
            if local_path.is_file():
                return local_path
        except Exception:
            pass

        public_url = (
            storage_path
            if str(storage_path).startswith("http")
            else supabase.storage.from_(PROFILE_BUCKET).get_public_url(str(storage_path))
        )

        cache_dir = (
            Path(__file__).resolve().parent.parent
            / ".cache"
            / "profile_photos"
        )
        cache_dir.mkdir(parents=True, exist_ok=True)

        cached_file = cache_dir / f"{int(user_id)}.png"

        response = requests.get(public_url, timeout=12)
        response.raise_for_status()
        cached_file.write_bytes(response.content)
        return cached_file

    except Exception as error:
        print(f"Gagal mengambil foto profil: {error}")
        return None


@st.cache_data(show_spinner=False, max_entries=256)
def _small_photo_base64(path_str: str, mtime_ns: int, max_px: int) -> str:
    """Downscaled PNG of a profile photo (cache key includes the file mtime)."""
    with Image.open(path_str) as img:
        img = img.convert("RGBA")
        img.thumbnail((max_px, max_px), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def get_profile_photo_base64(user_id: int, max_px: int = 160) -> Optional[str]:
    """Profile photo as small base64 PNG for avatars (it is shown at most ~124px)."""
    photo = get_profile_photo_path(user_id)
    if not photo:
        return None
    try:
        return _small_photo_base64(str(photo), photo.stat().st_mtime_ns, max_px)
    except Exception:
        try:
            return base64.b64encode(Path(photo).read_bytes()).decode("ascii")
        except Exception:
            return None


# =========================================================
# PREPARE PHOTO CROP
# =========================================================

def prepare_profile_photo_crop(uploaded_file):
    """Fit source photo into a fixed square crop canvas."""

    with Image.open(io.BytesIO(uploaded_file.getvalue())) as source:
        source = ImageOps.exif_transpose(source).convert("RGBA")

    if source.width < 32 or source.height < 32:
        raise ValueError("Resolusi foto profil terlalu kecil.")

    scale = min(
        PROFILE_CROP_CANVAS_SIZE / source.width,
        PROFILE_CROP_CANVAS_SIZE / source.height,
    )

    fitted_width = max(1, round(source.width * scale))
    fitted_height = max(1, round(source.height * scale))

    offset_x = (
        PROFILE_CROP_CANVAS_SIZE - fitted_width
    ) // 2

    offset_y = (
        PROFILE_CROP_CANVAS_SIZE - fitted_height
    ) // 2

    fitted = source.resize(
        (fitted_width, fitted_height),
        Image.Resampling.LANCZOS,
    )

    canvas = Image.new(
        "RGB",
        (
            PROFILE_CROP_CANVAS_SIZE,
            PROFILE_CROP_CANVAS_SIZE,
        ),
        "#E1E2DD",
    )

    canvas.paste(
        fitted.convert("RGB"),
        (offset_x, offset_y),
    )

    side = min(fitted_width, fitted_height)

    default_box = (
        offset_x,
        offset_x + side,
        offset_y,
        offset_y + side,
    )

    layout = (
        offset_x,
        offset_y,
        fitted_width,
        fitted_height,
    )

    return source, canvas, layout, default_box


# =========================================================
# CROP PHOTO
# =========================================================

def crop_profile_photo_from_box(
    source: Image.Image,
    box: dict,
    layout: tuple,
) -> Image.Image:

    offset_x, offset_y, fitted_width, fitted_height = layout

    side = max(
        1,
        min(
            int(box["width"]),
            int(box["height"]),
            fitted_width,
            fitted_height,
        ),
    )

    center_x = (
        float(box["left"]) + float(box["width"]) / 2
    )

    center_y = (
        float(box["top"]) + float(box["height"]) / 2
    )

    center_x = min(
        offset_x + fitted_width - side / 2,
        max(offset_x + side / 2, center_x),
    )

    center_y = min(
        offset_y + fitted_height - side / 2,
        max(offset_y + side / 2, center_y),
    )

    left = round(center_x - side / 2 - offset_x)
    top = round(center_y - side / 2 - offset_y)

    scale_x = fitted_width / source.width
    scale_y = fitted_height / source.height

    source_side = max(
        1,
        round(side / min(scale_x, scale_y)),
    )

    source_side = min(
        source_side,
        source.width,
        source.height,
    )

    source_left = min(
        source.width - source_side,
        max(0, round(left / scale_x)),
    )

    source_top = min(
        source.height - source_side,
        max(0, round(top / scale_y)),
    )

    return source.crop((
        source_left,
        source_top,
        source_left + source_side,
        source_top + source_side,
    ))


# =========================================================
# SAVE PROFILE PHOTO
# =========================================================

def validate_and_save_profile_photo(
    user_id: int,
    uploaded_file,
    cropped_image: Image.Image = None,
) -> tuple:

    mime_type = getattr(uploaded_file, "type", "") or ""

    if mime_type and mime_type not in ALLOWED_PROFILE_TYPES:
        return (
            False,
            "Format foto profil harus JPG, JPEG, PNG, atau WEBP.",
            None,
        )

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
                return (
                    False,
                    "Resolusi foto profil terlalu kecil.",
                    None,
                )

            if cropped_image is not None:
                image = ImageOps.exif_transpose(
                    cropped_image
                ).convert("RGBA")

            else:
                size = min(image.width, image.height)

                left = (image.width - size) // 2
                top = (image.height - size) // 2

                image = image.crop((
                    left,
                    top,
                    left + size,
                    top + size,
                ))

            image = image.resize(
                (256, 256),
                Image.Resampling.LANCZOS,
            )

            output = io.BytesIO()

            image.save(
                output,
                format="PNG",
                optimize=True,
            )

            image_bytes = output.getvalue()

    except Exception:
        return (
            False,
            "File bukan gambar yang valid atau rusak.",
            None,
        )

    # Path tetap untuk setiap pengguna.
    storage_path = f"{int(user_id)}/profile.png"

    try:
        supabase = get_supabase_client()

        # Upload foto ke Supabase Storage.
        supabase.storage.from_(PROFILE_BUCKET).upload(
            path=storage_path,
            file=image_bytes,
            file_options={
                "content-type": "image/png",
                "upsert": "true",
            },
        )

        # Simpan path Storage ke database.
        (
            supabase.table("users")
            .update({
                "profile_photo_path": storage_path,
            })
            .eq("id", int(user_id))
            .execute()
        )

    except Exception as error:
        print(f"Gagal menyimpan foto profil: {error}")

        return (
            False,
            "Foto profil gagal disimpan. Periksa konfigurasi Supabase Storage.",
            None,
        )

    get_profile_photo_path.clear()

    return (
        True,
        "Foto profil berhasil disimpan ke database.",
        storage_path,
    )


# =========================================================
# REMOVE PROFILE PHOTO
# =========================================================

def remove_profile_photo(user_id: int) -> tuple:

    try:
        supabase = get_supabase_client()

        rows = (
            supabase.table("users")
            .select("profile_photo_path")
            .eq("id", int(user_id))
            .limit(1)
            .execute()
            .data
            or []
        )

        storage_path = (
            rows[0].get("profile_photo_path")
            if rows
            else None
        )

        # Hapus file dari Storage.
        if storage_path:
            supabase.storage.from_(PROFILE_BUCKET).remove(
                [storage_path]
            )

        # Kosongkan path di tabel users.
        (
            supabase.table("users")
            .update({
                "profile_photo_path": None,
            })
            .eq("id", int(user_id))
            .execute()
        )

        get_profile_photo_path.clear()

        return True, "Foto profil berhasil dihapus."

    except Exception as error:
        print(f"Gagal menghapus foto profil: {error}")
        return False, "Foto profil gagal dihapus."
