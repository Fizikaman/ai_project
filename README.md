# ai_project

FastAPI-сервис с агентом на LangGraph/LangChain.

Основной функционал:

1. Ответы по внутренней документации (`docs/*.md`) через RAG.
2. Создание задач и комментариев к задачам через инструменты агента.
3. Хранение состояния диалогов и задач в PostgreSQL через SQLAlchemy.

## API

- `GET /health`
- `POST /ask`

## Обязательные переменные окружения

- `DATABASE_URL`
- `OLLAMA_MODEL`
- `OLLAMA_EMBEDDING_MODEL`
- `OLLAMA_BASE_URL`
- `DOCS_DIR`
- `LOG_LEVEL`

Шаблон: `.env.example`.

## Миграции БД

В проекте используется Alembic. Таблицы создаются миграциями, а не автоматически при старте API.

Локально:

```powershell
alembic upgrade head
```

Создать новую миграцию после изменения моделей:

```powershell
alembic revision -m "describe change"
```

## Развертывание через Docker

### 1. Создать `.env`

```powershell
cd D:\projects_it\ai_project
Copy-Item .env.example .env
```

### 2. Поднять стек

```powershell
docker compose up --build -d
```

Поднимутся:

- `ai_project_api`
- `ai_project_postgres`
- `ai_project_ollama`
- `ai_project_ollama_init`

При старте `ai_project_api` автоматически выполняет:

```bash
alembic upgrade head
```

Модели Ollama загружаются автоматически сервисом `ollama-init`:
- `${OLLAMA_MODEL}`
- `${OLLAMA_EMBEDDING_MODEL}`

### 3. Проверить сервис

```powershell
curl http://localhost:8000/health
```

Swagger UI:

- `http://localhost:8000/docs`

Если поменяли `OLLAMA_MODEL` или `OLLAMA_EMBEDDING_MODEL` в `.env`, перезапустите init-сервис:

```powershell
docker compose up -d ollama-init
docker compose up -d api
```

Если в API ошибка `model '...' not found (404)`, принудительно повторите загрузку моделей:

```powershell
docker compose up -d --force-recreate ollama-init
docker compose logs ollama-init
docker compose up -d --force-recreate api
```

## Примеры запросов

`POST /ask` через `curl`:

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","query":"Что такое RAG?"}'
```

`POST /ask` через PowerShell:

```powershell
$body = @{
  user_id = "demo-user"
  query = "Создай задачу: подготовить релиз"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/ask" `
  -ContentType "application/json" `
  -Body $body
```

## Остановка

```powershell
docker compose down
```

С удалением volume:

```powershell
docker compose down -v
```
