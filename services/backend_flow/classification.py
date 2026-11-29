"""Adapters for using the backend classifiers in BIOVA's existing scan UI."""

from .hewan_service import identifikasi_hewan
from .model_service import model_kelompok, model_jenis, model_tumbuhan
from .tumbuhan_service import identifikasi_tumbuhan


def check_model_availability(category):
    category = category.lower()
    if category == "hewan":
        available = model_jenis.tersedia() or model_kelompok.tersedia()
        message = (
            "Model identifikasi hewan tersedia."
            if available
            else "Model hewan belum tersedia."
        )
        return available, message

    if category == "tumbuhan":
        available = model_tumbuhan.tersedia()
        message = (
            "Model identifikasi tumbuhan tersedia."
            if available
            else "Model tumbuhan belum tersedia."
        )
        return available, message

    raise ValueError(f"Kategori tidak didukung: {category}")


def classify_image(category, image_bytes):
    category = category.lower()
    if category == "hewan":
        backend_result = identifikasi_hewan(image_bytes)
        predicted_group = backend_result.get("kelompok")
    elif category == "tumbuhan":
        backend_result = identifikasi_tumbuhan(image_bytes)
        predicted_group = backend_result.get("nama")
    else:
        raise ValueError(f"Kategori tidak didukung: {category}")

    status = backend_result["status"]
    if status == "berhasil":
        result_status = "success"
    elif status == "model_tidak_tersedia":
        result_status = "model_unavailable"
    else:
        result_status = "low_confidence"

    return {
        "status": result_status,
        "category": category,
        "predicted_group": predicted_group,
        "confidence": backend_result.get("confidence", 0.0),
        "message": backend_result.get("catatan", ""),
        "backend_result": backend_result,
    }
