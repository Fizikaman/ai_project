import importlib
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from langchain_core.messages import AIMessage, HumanMessage


class StateStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_file = Path(f"app/test_state_store_{uuid4().hex}.db")

        env = {
            "OLLAMA_MODEL": "model-x",
            "OLLAMA_EMBEDDING_MODEL": "embed-x",
            "OLLAMA_BASE_URL": "http://localhost:11434",
            "DOCS_DIR": "./docs",
            "LOG_LEVEL": "INFO",
            "DATABASE_URL": f"sqlite:///./{self.db_file.as_posix()}",
        }
        self._env_patch = patch.dict(os.environ, env, clear=False)
        self._env_patch.start()

        for module_name in ("settings.config", "app.db", "app.state_store"):
            sys.modules.pop(module_name, None)

        self.db = importlib.import_module("app.db")
        self.store = importlib.import_module("app.state_store")
        self.db.init_db()

    def tearDown(self) -> None:
        self._env_patch.stop()
        db_module = sys.modules.get("app.db")
        if db_module is not None and hasattr(db_module, "engine"):
            db_module.engine.dispose()
        for module_name in ("settings.config", "app.db", "app.state_store"):
            sys.modules.pop(module_name, None)
        if self.db_file.exists():
            self.db_file.unlink()

    def test_save_and_load_user_state_roundtrip(self) -> None:
        state = {
            "messages": [HumanMessage(content="hello"), AIMessage(content="hi")],
            "task_id": "TSI-10",
            "last_topic": None,
        }
        self.store.save_user_state("user-1", state)
        loaded = self.store.load_user_state("user-1")

        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(loaded["task_id"], "TSI-10")
        self.assertEqual(len(loaded["messages"]), 2)
        self.assertEqual(loaded["messages"][0].content, "hello")
        self.assertEqual(loaded["messages"][1].content, "hi")

    def test_load_missing_user_returns_none(self) -> None:
        loaded = self.store.load_user_state("missing-user")
        self.assertIsNone(loaded)
