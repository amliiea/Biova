import tempfile
import unittest
from pathlib import Path
from unittest import mock

from services import model3d_service as m3


class TestModel3D(unittest.TestCase):
    def test_hewan_tanpa_slug(self):
        self.assertIsNone(m3.cari_model_hewan("Kucing"))

    def test_file_ada(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "angsa.glb").write_bytes(b"glb")
            with mock.patch.object(m3, "ASSET_DIR", Path(d)), mock.patch.object(m3, "PROJECT_DIR", Path(d)):
                self.assertEqual(m3.lokasi_model_hewan("Angsa"), "angsa.glb")
                self.assertIn("<script", m3.buat_html_model_3d(m3.cari_model_hewan("Angsa")))

    def test_path_di_luar_folder_ditolak(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(m3, "ASSET_DIR", Path(d)):
                with self.assertRaises(ValueError):
                    m3.buat_html_model_3d(Path(__file__))


if __name__ == "__main__":
    unittest.main()
