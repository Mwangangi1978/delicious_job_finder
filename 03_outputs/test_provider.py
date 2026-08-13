import importlib.util
import os
import pathlib
import unittest

MODULE_PATH = pathlib.Path(__file__).with_name("llm.py")
spec = importlib.util.spec_from_file_location("gtm_llm", MODULE_PATH)
llm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(llm)


class ProviderSelectionTests(unittest.TestCase):
    def setUp(self):
        self.env = {
            "ANTHROPIC_API_KEY": os.environ.get("ANTHROPIC_API_KEY"),
            "MISTRAL_API_KEY": os.environ.get("MISTRAL_API_KEY"),
            "LLM_PROVIDER": os.environ.get("LLM_PROVIDER"),
        }

    def tearDown(self):
        for key, value in self.env.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def test_explicit_mistral_override_wins(self):
        os.environ["ANTHROPIC_API_KEY"] = "anthropic-key"
        os.environ["MISTRAL_API_KEY"] = "mistral-key"
        os.environ["LLM_PROVIDER"] = "mistral"
        self.assertEqual(llm.provider(), "mistral")

    def test_invalid_provider_raises_clear_error(self):
        os.environ["MISTRAL_API_KEY"] = "mistral-key"
        os.environ["LLM_PROVIDER"] = "groq"
        with self.assertRaises(llm.NoProviderError):
            llm.provider()


if __name__ == "__main__":
    unittest.main()
