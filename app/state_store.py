from __future__ import annotations

import json
import logging
from typing import Any

from langchain_core.messages import BaseMessage, messages_from_dict, messages_to_dict

from app.db import SessionLocal, UserStateModel

logger = logging.getLogger("agent")


def load_user_state(user_id: str) -> dict[str, Any] | None:
    with SessionLocal() as session:
        row = session.get(UserStateModel, user_id)
        if row is None:
            return None

        try:
            message_payload = json.loads(row.messages_json)
            messages: list[BaseMessage] = messages_from_dict(message_payload)
        except Exception as exc:
            logger.error("Не удалось прочитать состояние пользователя", extra={"user_id": user_id, "error": str(exc)})
            return None

        return {
            "messages": messages,
            "task_id": row.task_id,
            "last_topic": None,
        }


def save_user_state(user_id: str, state: dict[str, Any]) -> None:
    messages = state.get("messages", [])
    task_id = state.get("task_id")
    payload = json.dumps(messages_to_dict(messages), ensure_ascii=False)

    with SessionLocal() as session:
        row = session.get(UserStateModel, user_id)
        if row is None:
            row = UserStateModel(user_id=user_id, messages_json=payload, task_id=task_id)
            session.add(row)
        else:
            row.messages_json = payload
            row.task_id = task_id
        session.commit()
