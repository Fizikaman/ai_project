import importlib
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage


class MainApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_file = Path(f"app/test_main_api_{uuid4().hex}.db")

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

        for module_name in ("settings.config", "app.db", "app.state_store", "app.main", "app.agent"):
            sys.modules.pop(module_name, None)

        fake_agent = types.ModuleType("app.agent")
        fake_agent.State = dict

        class FakeGraph:
            def invoke(self, state):
                messages = list(state.get("messages", []))
                messages.append(AIMessage(content="stub-answer"))
                return {
                    "messages": messages,
                    "task_id": state.get("task_id"),
                    "last_topic": state.get("last_topic"),
                }

        fake_agent.app = FakeGraph()
        sys.modules["app.agent"] = fake_agent

        db = importlib.import_module("app.db")
        db.init_db()
        self.main = importlib.import_module("app.main")

    def tearDown(self) -> None:
        self._env_patch.stop()
        db_module = sys.modules.get("app.db")
        if db_module is not None and hasattr(db_module, "engine"):
            db_module.engine.dispose()
        for module_name in ("settings.config", "app.db", "app.state_store", "app.main", "app.agent"):
            sys.modules.pop(module_name, None)
        if self.db_file.exists():
            self.db_file.unlink()

    def test_health_endpoint(self) -> None:
        with TestClient(self.main.app) as client:
            response = client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_ask_persists_dialog_state_between_requests(self) -> None:
        with TestClient(self.main.app) as client:
            first = client.post("/ask", json={"user_id": "u-1", "query": "hello"})
            second = client.post("/ask", json={"user_id": "u-1", "query": "next"})

        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(first.json()["answer"], "stub-answer")
        self.assertEqual(second.json()["answer"], "stub-answer")

        state_store = importlib.import_module("app.state_store")
        loaded = state_store.load_user_state("u-1")

        self.assertIsNotNone(loaded)
        assert loaded is not None
        self.assertEqual(len(loaded["messages"]), 4)
        self.assertEqual(loaded["messages"][0].content, "hello")
        self.assertEqual(loaded["messages"][2].content, "next")
