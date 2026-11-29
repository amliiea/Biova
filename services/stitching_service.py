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


def _validate_panorama(pano: np.ndarray, images: List[np.ndarray]) -> bool:
    if pano is None or pano.size == 0:
        return False

    h, w = pano.shape[:2]
    if h < 100 or w < 100:
        return False

    ratio = w / h
    if ratio < 0.5 or ratio > 12:
        return False

    mask = np.any(pano > 0, axis=2)
    coverage = np.count_nonzero(mask) / mask.size
    if coverage < 0.60:
        return False

    widest_input = max(im.shape[1] for im in images)
    if w < widest_input * 1.05:
        return False

    return True


def _try_stitch(images: List[np.ndarray], *, confidence: float = 1.0) -> np.ndarray:
    stitcher = cv.Stitcher_create(cv.Stitcher_PANORAMA)
    stitcher.setPanoConfidenceThresh(confidence)
    stitcher.setRegistrationResol(0.8)
    stitcher.setSeamEstimationResol(0.2)
    stitcher.setCompositingResol(-1)

    status, pano = stitcher.stitch(images)
    if status != cv.Stitcher_OK or pano is None:
        raise ValueError(_ERRORS.get(status, "Stitching gagal."))

    if hasattr(stitcher, "component"):
        components = stitcher.component()
        if len(components) != len(images):
            raise ValueError("Tidak semua foto berhasil digabungkan.")

    if not _validate_panorama(pano, images):
        raise ValueError(
            "Hasil panorama memiliki distorsi atau area kosong yang berlebihan."
        )

    return pano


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

    attempts = [
        (prepared, 1.0),
        (prepared, 0.8),
        (prepared, 0.6),
        (enhanced, 0.8),
        (enhanced, 0.6),
    ]

    errors: List[str] = []
    for input_images, confidence in attempts:
        try:
            pano = _try_stitch(input_images, confidence=confidence)
            stitched_rgb = cv.cvtColor(pano, cv.COLOR_BGR2RGB)
            result_pil = Image.fromarray(stitched_rgb)
            return True, result_pil, "Foto berhasil digabungkan menjadi panorama!"
        except (ValueError, cv.error) as exc:
            errors.append(f"Confidence {confidence}: {exc}")
        except Exception as exc:
            errors.append(f"Confidence {confidence}: {exc}")

    return (
        False,
        None,
        "Foto belum dapat disatukan dengan baik.\n" + "\n".join(errors),
    )


def get_image_download_bytes(img: Image.Image, format: str = "JPEG") -> bytes:
    """Converts a PIL image to bytes buffer for Streamlit download button."""
    buf = io.BytesIO()
    img.save(buf, format=format, quality=95)
    return buf.getvalue()
