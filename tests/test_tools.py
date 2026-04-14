import importlib
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4


class ToolsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.db_file = Path(f"app/test_tools_{uuid4().hex}.db")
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

        for module_name in ("settings.config", "app.db", "app.tools"):
            sys.modules.pop(module_name, None)

        self.db = importlib.import_module("app.db")
        self.tools = importlib.import_module("app.tools")
        self.db.init_db()

    def tearDown(self) -> None:
        self._env_patch.stop()
        db_module = sys.modules.get("app.db")
        if db_module is not None and hasattr(db_module, "engine"):
            db_module.engine.dispose()
        for module_name in ("settings.config", "app.db", "app.tools"):
            sys.modules.pop(module_name, None)
        if self.db_file.exists():
            self.db_file.unlink()

    def test_create_task_persists_task(self) -> None:
        task_id = self.tools.create_task.invoke({"description": "Prepare release notes"})
        self.assertRegex(task_id, r"^TSI-\d+$")

        with self.db.SessionLocal() as session:
            task = session.query(self.db.TaskModel).filter(self.db.TaskModel.external_id == task_id).one_or_none()

        self.assertIsNotNone(task)
        assert task is not None
        self.assertEqual(task.description, "Prepare release notes")
        self.assertEqual(task.status, "open")

    def test_add_comment_persists_comment(self) -> None:
        task_id = self.tools.create_task.invoke({"description": "Create pipeline"})
        result = self.tools.add_comment.invoke({"task_id": task_id, "comment": "Done first draft"})
        self.assertIn(task_id, result)

        with self.db.SessionLocal() as session:
            task = session.query(self.db.TaskModel).filter(self.db.TaskModel.external_id == task_id).one()
            comments = session.query(self.db.TaskCommentModel).filter(self.db.TaskCommentModel.task_id == task.id).all()

        self.assertEqual(len(comments), 1)
        self.assertEqual(comments[0].comment, "Done first draft")

    def test_add_comment_to_missing_task_raises_error(self) -> None:
        with self.assertRaises(ValueError):
            self.tools.add_comment.invoke({"task_id": "TSI-999999", "comment": "x"})
