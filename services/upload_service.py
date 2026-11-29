"""BIOVA Image Upload Service
Validates uploaded image files (type, size, integrity) and computes unique hashes.
"""

import hashlib
import io
from typing import Tuple, Optional
from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
    HEIF_SUPPORT_AVAILABLE = True
except ImportError:
    HEIF_SUPPORT_AVAILABLE = False

ALLOWED_EXTENSIONS = {
    "jpg", "jpeg", "jpe", "jfif", "png", "webp", "bmp", "gif",
    "tif", "tiff", "heic", "heif", "avif", "ico", "pbm", "pgm",
    "ppm", "pnm",
}
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB


def _ensure_heif_support() -> bool:
    """Load HEIF support lazily if it was installed after app startup."""
    global HEIF_SUPPORT_AVAILABLE
    if HEIF_SUPPORT_AVAILABLE:
        return True
    try:
        from pillow_heif import register_heif_opener

        register_heif_opener()
        HEIF_SUPPORT_AVAILABLE = True
    except ImportError:
        return False
    return True


def validate_and_process_upload(uploaded_file) -> Tuple[bool, str, Optional[Image.Image], str]:
    """Validates an uploaded image and decodes it safely with PIL.
    Returns: (is_valid, message, PIL.Image or None, sha256_hash).
    """
    if uploaded_file is None:
        return False, "Tidak ada file yang diunggah.", None, ""

    # Check extension
    filename = uploaded_file.name.lower()
    ext = filename.rsplit(".", 1)[-1] if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        return False, f"Format file .{ext} tidak didukung. Unggah file gambar raster seperti JPG, PNG, WebP, HEIC, GIF, TIFF, atau BMP.", None, ""

    # Check file size
    bytes_data = uploaded_file.getvalue()
    if len(bytes_data) > MAX_FILE_SIZE_BYTES:
        return False, "Ukuran file melebihi batas maksimum 10 MB.", None, ""

    # Compute SHA-256 hash for anti-duplication tracking
    img_hash = hashlib.sha256(bytes_data).hexdigest()

    # Verify image integrity using Pillow
    try:
        if ext in {"heic", "heif", "avif"}:
            _ensure_heif_support()
        img = Image.open(io.BytesIO(bytes_data))
        img.verify()  # Fast structural verification
        # Reopen because verify() closes the file pointer
        img = Image.open(io.BytesIO(bytes_data))
        img.load()  # Full image decode into memory
        img = ImageOps.exif_transpose(img).copy()
        
        # Verify reasonable resolution
        if img.width < 32 or img.height < 32:
            return False, "Resolusi gambar terlalu kecil (minimal 32x32 piksel).", None, ""

        return True, "Validasi gambar berhasil.", img, img_hash
    except Exception as e:
        if ext in {"heic", "heif", "avif"} and not HEIF_SUPPORT_AVAILABLE:
            return False, "Format HEIC/HEIF/AVIF belum bisa dibuka. Pasang dependensi pillow-heif.", None, ""
        return False, f"File gambar rusak atau tidak dapat diproses: {str(e)}", None, ""
