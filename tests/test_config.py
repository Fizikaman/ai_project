import importlib
import os
import sys
import unittest
from unittest.mock import patch


class SettingsConfigTests(unittest.TestCase):
    def test_settings_read_from_environment(self) -> None:
        env = {
            "OLLAMA_MODEL": "model-x",
            "OLLAMA_EMBEDDING_MODEL": "embed-x",
            "OLLAMA_BASE_URL": "http://localhost:11434",
            "DOCS_DIR": "./docs",
            "LOG_LEVEL": "DEBUG",
            "DATABASE_URL": "sqlite:///./app/test_config.db",
        }
        with patch.dict(os.environ, env, clear=False):
            sys.modules.pop("settings.config", None)
            config = importlib.import_module("settings.config")
            importlib.reload(config)

            self.assertEqual(config.settings.ollama_model, "model-x")
            self.assertEqual(config.settings.ollama_embedding_model, "embed-x")
            self.assertEqual(config.settings.ollama_base_url, "http://localhost:11434")
            self.assertEqual(config.settings.docs_dir, "./docs")
            self.assertEqual(config.settings.log_level, "DEBUG")
            self.assertEqual(config.settings.database_url, "sqlite:///./app/test_config.db")
