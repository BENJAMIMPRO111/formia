import unittest
from unittest.mock import patch
from formia.setup_ai import MODELS,install_ai
class SetupTest(unittest.TestCase):
    def test_local_models(self):
        self.assertEqual(MODELS["text"],"qwen2.5:1.5b")
        self.assertEqual(MODELS["vision"],"moondream")
    def test_skip_existing(self):
        with patch("formia.setup_ai.os.name","nt"),patch("formia.setup_ai.find_ollama",return_value="ollama.exe"),patch("formia.setup_ai.installed_models",return_value=["qwen2.5:1.5b"]),patch("formia.setup_ai.subprocess.run") as run:
            self.assertIn("pronta",install_ai(False,lambda _:None))
            run.assert_not_called()
