# ai_project

FastAPI-сервис с агентом (LangGraph + LangChain), RAG по `docs/*.md` и хранением состояния диалога в БД через SQLAlchemy.

## Конфиг

Приложение читает настройки из переменных окружения (все обязательны):

- `DATABASE_URL` (по умолчанию PostgreSQL)
- `OLLAMA_MODEL`
- `OLLAMA_EMBEDDING_MODEL`
- `DOCS_DIR`
- `LOG_LEVEL`

Пример: `.env.example`.

Перед запуском создайте `.env`:

```powershell
Copy-Item .env.example .env
```

Если не задать обязательные переменные, приложение не запустится.

## Запуск

```powershell
cd D:\projects_it\ai_project
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
