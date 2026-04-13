import logging

from fastapi import FastAPI, HTTPException
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

from app.agent import State, app as agent_graph
from app.db import init_db
from app.log import setup_logging
from app.state_store import load_user_state, save_user_state

setup_logging()
logger = logging.getLogger("agent")

app = FastAPI(title="Agent")


class QueryRequest(BaseModel):
    user_id: str
    query: str


@app.on_event("startup")
async def startup() -> None:
    init_db()
    logger.info("База данных инициализирована")


@app.post("/ask")
async def ask(request: QueryRequest):
    try:
        state = load_user_state(request.user_id)
        if state is not None:
            state["messages"].append(HumanMessage(content=request.query))
        else:
            state = State(
                messages=[HumanMessage(content=request.query)],
                task_id=None,
                last_topic=None,
            )

        logger.info("Обработка запроса", extra={"user_id": request.user_id})
        final_state = agent_graph.invoke(state)
        save_user_state(request.user_id, final_state)

        last_message = final_state["messages"][-1]
        answer = getattr(last_message, "content", str(last_message))
        logger.info("Ответ сгенерирован", extra={"user_id": request.user_id})
        return {"answer": answer}

    except Exception as exc:
        logger.error("Ошибка при обработке запроса", extra={"error": str(exc)})
        raise HTTPException(status_code=500, detail="Сервис временно недоступен")


@app.get("/health")
async def health():
    return {"status": "ok"}
