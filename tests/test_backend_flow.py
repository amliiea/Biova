import unittest
from unittest import mock

from services.backend_flow.hewan_service import identifikasi_hewan
from services.backend_flow.classification import classify_image
from services.backend_flow.model_service import ModelUnavailableError
from services.backend_flow.tumbuhan_service import identifikasi_tumbuhan


class ModelStub:
    def __init__(self, result=None, unavailable=False):
        self.result = result
        self.unavailable = unavailable

    def prediksi(self, _image_bytes):
        if self.unavailable:
            raise ModelUnavailableError("model tidak ada")
        name, confidence = self.result
        return name, confidence, {name: confidence}


class BackendFlowTests(unittest.TestCase):
    def test_animal_name_and_group_are_combined(self):
        result = identifikasi_hewan(
            b"unused",
            ModelStub(("Rusa", 0.9)),
            ModelStub(("Mamalia", 0.9)),
        )

        self.assertEqual(result["status"], "berhasil")
        self.assertEqual((result["nama"], result["kelompok"]), ("Rusa", "Mamalia"))
        self.assertTrue(result["model_3d"]["tersedia"])

    def test_low_confidence_conflict_falls_back_to_group(self):
        result = identifikasi_hewan(
            b"unused",
            ModelStub(("Rusa", 0.75)),
            ModelStub(("Aves", 0.9)),
        )

        self.assertEqual(result["status"], "berhasil")
        self.assertIsNone(result["nama"])
        self.assertEqual(result["kelompok"], "Aves")

    def test_missing_plant_model_is_reported(self):
        result = identifikasi_tumbuhan(b"unused")

        self.assertEqual(result["status"], "model_tidak_tersedia")

    def test_classifier_adapter_preserves_backend_details(self):
        backend_result = {
            "status": "berhasil",
            "nama": "Rusa",
            "kelompok": "Mamalia",
            "confidence": 0.9,
            "catatan": "",
            "model_3d": {"tersedia": True, "path": "models/backend_flow/3d/rusa.glb"},
            "edukasi": {"khusus": {"nama": "Rusa"}},
        }
        with mock.patch(
            "services.backend_flow.classification.identifikasi_hewan",
            return_value=backend_result,
        ):
            result = classify_image("hewan", b"unused")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["predicted_group"], "Mamalia")
        self.assertEqual(result["backend_result"], backend_result)


if __name__ == "__main__":
    unittest.main()
