# ai_project

Сервис на FastAPI с LLM-агентом для двух задач:

1. Ответы по внутренней документации (`docs/*.md`) через RAG.
2. Обработка task-команд через инструменты агента.

Состояние диалога хранится в PostgreSQL через SQLAlchemy.

## Что внутри

- API: `POST /ask`, `GET /health`
- Агент: LangGraph + LangChain + Ollama
- Хранение состояния: SQLAlchemy (`user_states`)
- Документация для RAG: папка `docs`

## Переменные окружения

Все переменные обязательны:

- `DATABASE_URL`
- `OLLAMA_MODEL`
- `OLLAMA_EMBEDDING_MODEL`
- `OLLAMA_BASE_URL`
- `DOCS_DIR`
- `LOG_LEVEL`

Пример: `.env.example`.

## Развертывание через Docker

### 1. Подготовить `.env`
```
скопировать .env.example в .env
```

По умолчанию:

- `DATABASE_URL` уже настроен на контейнер `postgres` в `docker-compose`.
- `OLLAMA_BASE_URL=http://host.docker.internal:11434` (API-контейнер обращается к Ollama на хосте).

Если Ollama у вас в другом месте, поменяйте `OLLAMA_BASE_URL`.

### 2. Запустить сервисы

```
docker compose up --build -d
```

Запустятся:

- `ai_project_postgres` (PostgreSQL)
- `ai_project_api` (FastAPI-приложение)

### 3. Проверить

```powershell
curl http://localhost:8000/health
```

Ожидаемый ответ:

```json
{"status":"ok"}
```

Swagger UI:

- `http://localhost:8000/docs`

### Примеры запросов к API

Проверка health:

```powershell
curl http://localhost:8000/health
```

Запрос к агенту (`POST /ask`) через `curl`:

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","query":"Что такое RAG?"}'
```

### 4. Остановить

```powershell
docker compose down
```

Если нужно удалить volume базы:

```powershell
docker compose down -v
```

## Локальный запуск без Docker

```powershell
cd D:\projects_it\ai_project
.\.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
