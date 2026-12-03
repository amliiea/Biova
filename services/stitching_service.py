"""BIOVA Image Stitching Service.

Implements a more robust OpenCV Stitcher pipeline (multi-attempt,
contrast enhancement, and result validation) adapted from the team's
reference implementation.
"""

import io
from typing import List, Tuple, Optional

import cv2 as cv
import numpy as np
from PIL import Image


_ERRORS = {
    1: "Tidak cukup kecocokan antarfoto.",
    2: "Posisi kamera tidak dapat diperkirakan.",
    3: "Parameter kamera tidak dapat diselaraskan.",
}


def _prepare_image(image: np.ndarray, *, max_size: int = 1800) -> np.ndarray:
    h, w = image.shape[:2]
    scale = min(1.0, max_size / max(h, w))
    if scale < 1.0:
        image = cv.resize(
            image,
            (round(w * scale), round(h * scale)),
            interpolation=cv.INTER_AREA,
        )
    return np.ascontiguousarray(image)


def _improve_contrast(image: np.ndarray) -> np.ndarray:
    lab = cv.cvtColor(image, cv.COLOR_BGR2LAB)
    l, a, b = cv.split(lab)

    clahe = cv.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    return cv.cvtColor(cv.merge((l, a, b)), cv.COLOR_LAB2BGR)


def _valid_mask(pano: np.ndarray) -> np.ndarray:
    """Pixels that belong to the photo (not the black filler OpenCV leaves around it).

    Only black regions connected to the border count as empty, so genuinely dark
    pixels inside the photo (shadows, hair) are kept.
    """
    h, w = pano.shape[:2]
    black = (pano.max(axis=2) <= 3).astype(np.uint8)
    # Close tiny gaps so jagged seams don't leak into the photo.
    black = cv.morphologyEx(black, cv.MORPH_OPEN, np.ones((3, 3), np.uint8))

    flood = black.copy() * 255
    ff_mask = np.zeros((h + 2, w + 2), np.uint8)
    for x in range(0, w, max(1, w // 200)):
        for y in (0, h - 1):
            if flood[y, x] == 255:
                cv.floodFill(flood, ff_mask, (x, y), 128)
    for y in range(0, h, max(1, h // 200)):
        for x in (0, w - 1):
            if flood[y, x] == 255:
                cv.floodFill(flood, ff_mask, (x, y), 128)
    return flood != 128


def _largest_inner_rect(mask: np.ndarray) -> Tuple[int, int, int, int]:
    """Largest axis-aligned rectangle that lies fully inside ``mask``.

    Classic "maximal rectangle in a histogram" scan on a downscaled mask.
    Returns (x, y, w, h) in full-resolution coordinates.
    """
    h, w = mask.shape
    scale = min(1.0, 500.0 / max(h, w))
    small = cv.resize(
        mask.astype(np.uint8),
        (max(1, round(w * scale)), max(1, round(h * scale))),
        interpolation=cv.INTER_AREA,
    )
    # A downscaled pixel only counts when it is fully inside the photo.
    small = cv.erode((small >= 1).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0

    sh, sw = small.shape
    heights = np.zeros(sw, dtype=np.int32)
    best = (0, 0, 0, 0, 0)  # area, x, y, w, h
    for row in range(sh):
        heights = np.where(small[row], heights + 1, 0)
        stack: List[int] = []
        for col in range(sw + 1):
            cur = heights[col] if col < sw else 0
            while stack and heights[stack[-1]] >= cur:
                top = stack.pop()
                height = int(heights[top])
                left = stack[-1] + 1 if stack else 0
                width = col - left
                area = height * width
                if area > best[0]:
                    best = (area, left, row - height + 1, width, height)
            stack.append(col)

    _, x, y, rw, rh = best
    if rw == 0 or rh == 0:
        return 0, 0, w, h
    inv = 1.0 / scale
    x0 = min(w - 1, int(np.ceil(x * inv)))
    y0 = min(h - 1, int(np.ceil(y * inv)))
    x1 = max(x0 + 1, min(w, int((x + rw) * inv)))
    y1 = max(y0 + 1, min(h, int((y + rh) * inv)))
    return x0, y0, x1 - x0, y1 - y0


def _crop_to_content(pano: np.ndarray) -> Tuple[np.ndarray, float]:
    """Remove the jagged black border. Returns (cropped, kept_fraction_of_photo)."""
    mask = _valid_mask(pano)
    photo_area = max(1, int(np.count_nonzero(mask)))
    x, y, w, h = _largest_inner_rect(mask)
    cropped = pano[y : y + h, x : x + w]
    return np.ascontiguousarray(cropped), (w * h) / photo_area


def _validate_panorama(pano: np.ndarray, images: List[np.ndarray], kept: float) -> Optional[str]:
    """Return an error message when the cropped panorama is not usable."""
    if pano is None or pano.size == 0:
        return "Hasil panorama kosong."

    h, w = pano.shape[:2]
    if h < 100 or w < 100:
        return "Hasil panorama terlalu kecil."

    ratio = w / h
    if ratio < 0.4 or ratio > 12:
        return "Hasil panorama terdistorsi."

    # Strongly warped results keep only a small rectangle after cropping.
    if kept < 0.55:
        return "Hasil panorama terlalu melengkung atau miring."

    # A real panorama must show more than any single input photo.
    widest_input = max(im.shape[1] for im in images)
    tallest_input = max(im.shape[0] for im in images)
    if w < widest_input * 1.05 and h < tallest_input * 1.05:
        return "Foto hampir tidak bertambah luas setelah digabung."

    return None


def _try_stitch(
    images: List[np.ndarray],
    *,
    register_with: Optional[List[np.ndarray]] = None,
    confidence: float = 1.0,
    mode: int = cv.Stitcher_PANORAMA,
) -> Tuple[np.ndarray, float]:
    """Stitch, crop and validate. Alignment may use other (enhanced) images, but
    the output is always composed from the original photos so colours stay natural."""
    stitcher = cv.Stitcher_create(mode)
    stitcher.setPanoConfidenceThresh(confidence)
    stitcher.setRegistrationResol(0.6)
    stitcher.setSeamEstimationResol(0.1)
    stitcher.setCompositingResol(-1)

    status = stitcher.estimateTransform(register_with or images)
    if status != cv.Stitcher_OK:
        raise ValueError(_ERRORS.get(status, "Stitching gagal."))

    if hasattr(stitcher, "component"):
        components = stitcher.component()
        if len(components) != len(images):
            raise ValueError("Tidak semua foto berhasil digabungkan.")

    status, pano = stitcher.composePanorama(images)
    if status != cv.Stitcher_OK or pano is None:
        raise ValueError(_ERRORS.get(status, "Stitching gagal."))

    cropped, kept = _crop_to_content(pano)
    problem = _validate_panorama(cropped, images, kept)
    if problem:
        raise ValueError(problem)

    return cropped, kept


def stitch_images(pil_images: List[Image.Image]) -> Tuple[bool, Optional[Image.Image], str]:
    """Stitches a list of PIL Images into a panoramic image using OpenCV.
    Returns: (success, stitched_pil_image, status_message).
    """
    if len(pil_images) < 2:
        return (
            False,
            None,
            "Minimal 2 foto dengan area tumpang tindih (overlap) diperlukan untuk membuat panorama.",
        )

    if len(pil_images) > 3:
        return False, None, "Pilih maksimal 3 foto untuk membuat panorama."

    cv_images: List[np.ndarray] = []
    for img in pil_images:
        rgb = np.array(img.convert("RGB"))
        bgr = cv.cvtColor(rgb, cv.COLOR_RGB2BGR)
        cv_images.append(bgr)

    if any(im is None or im.ndim != 3 or im.shape[2] != 3 for im in cv_images):
        return False, None, "Ada foto yang tidak dapat dibaca."

    prepared = [_prepare_image(im) for im in cv_images]
    enhanced = [_improve_contrast(im) for im in prepared]

    # (registration images, confidence, mode). Output always uses `prepared`.
    attempts = [
        (prepared, 1.0, cv.Stitcher_PANORAMA),
        (enhanced, 0.8, cv.Stitcher_PANORAMA),
        (prepared, 0.6, cv.Stitcher_PANORAMA),
        (enhanced, 0.5, cv.Stitcher_PANORAMA),
        # Fallback for photos taken while walking sideways (flat scenes).
        (prepared, 0.6, cv.Stitcher_SCANS),
    ]

    best: Optional[Tuple[np.ndarray, float]] = None
    errors: List[str] = []
    for register_with, confidence, mode in attempts:
        try:
            pano, kept = _try_stitch(
                prepared,
                register_with=register_with,
                confidence=confidence,
                mode=mode,
            )
        except Exception as exc:  # includes cv.error
            errors.append(f"Confidence {confidence}: {exc}")
            continue
        if best is None or kept > best[1]:
            best = (pano, kept)
        # Good enough: little had to be cropped away, stop trying.
        if kept >= 0.8:
            break

    if best is not None:
        stitched_rgb = cv.cvtColor(best[0], cv.COLOR_BGR2RGB)
        return True, Image.fromarray(stitched_rgb), "Foto berhasil digabungkan menjadi panorama!"

    return (
        False,
        None,
        "Foto belum dapat disatukan dengan baik. Pastikan setiap foto saling "
        "tumpang tindih sekitar 30–50%, diambil dari posisi yang sama dengan "
        "memutar HP perlahan, dan pencahayaannya mirip.\n" + "\n".join(errors),
    )


def get_image_download_bytes(img: Image.Image, format: str = "JPEG") -> bytes:
    """Converts a PIL image to bytes buffer for Streamlit download button."""
    buf = io.BytesIO()
    img.save(buf, format=format, quality=95)
    return buf.getvalue()
