import logging
import re

from langchain_core.tools import tool

from app.db import SessionLocal, TaskCommentModel, TaskModel
from app.retriever import get_retriever

logger = logging.getLogger("agent")


@tool
def search_docs(query: str) -> str:
    """
    Search internal markdown docs and return only relevant fragments.
    """
    try:
        retriever = get_retriever()
        docs = retriever.invoke(query)

        if not docs:
            logger.debug("Search did not return results")
            return "No information found in docs for this query."

        contents = [doc.page_content.strip() for doc in docs if doc.page_content.strip()]
        if not contents:
            return "No information found in docs for this query."

        return "\n\n".join(contents)
    except Exception as exc:
        logger.error("search_docs failed", extra={"error": str(exc)})
        return "Failed to search docs."


@tool
def create_task(description: str) -> str:
    """
    Create task in DB and return ID in format TSI-123.
    """
    description = (description or "").strip()
    if not description:
        raise ValueError("Task description must not be empty")

    with SessionLocal() as session:
        task = TaskModel(description=description, status="open", external_id="PENDING")
        session.add(task)
        session.flush()
        task.external_id = f"TSI-{task.id}"
        session.commit()
        return task.external_id


@tool
def add_comment(task_id: str, comment: str) -> str:
    """
    Add comment to an existing task.
    """
    if not re.match(r"^TSI-\d+$", task_id):
        raise ValueError("Invalid task_id format")

    comment = (comment or "").strip()
    if not comment:
        raise ValueError("Comment must not be empty")

    with SessionLocal() as session:
        task = session.query(TaskModel).filter(TaskModel.external_id == task_id).one_or_none()
        if task is None:
            raise ValueError(f"Task {task_id} not found")

        session.add(TaskCommentModel(task_id=task.id, comment=comment))
        session.commit()

    return f"Comment added to task {task_id}"
