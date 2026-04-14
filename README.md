# ai_project

FastAPI-сервис с агентом на LangGraph/LangChain и локальной LLM (Ollama).

Что умеет проект:
1. Отвечать на вопросы по внутренним `.md` документам из папки `docs` (RAG).
2. Создавать задачи в БД (`TSI-<id>`).
3. Добавлять комментарии к существующим задачам.
4. Хранить состояние диалога по `user_id` между запросами.

## API

- `GET /health`
- `POST /ask`

### `POST /ask`: контракт

URL:
`http://localhost:8000/ask`

Тело запроса:

```json
{
  "user_id": "demo-user",
  "query": "Что такое RAG?"
}
```

Ответ:

```json
{
  "answer": "..."
}
```

## Переменные окружения

Обязательные:
- `DATABASE_URL`
- `OLLAMA_MODEL`
- `OLLAMA_EMBEDDING_MODEL`
- `OLLAMA_BASE_URL`
- `DOCS_DIR`
- `LOG_LEVEL`

Шаблон: `.env.example`.

## Запуск через Docker

1. Создать `.env`:

```powershell
cd D:\projects_it\ai_project
Copy-Item .env.example .env
```

2. Поднять сервисы:

```powershell
docker compose up --build -d
```

Будут подняты контейнеры:
- `ai_project_api`
- `ai_project_postgres`
- `ai_project_ollama`
- `ai_project_ollama_init`

`api` на старте применяет миграции:

```bash
alembic upgrade head
```

Swagger UI:
`http://localhost:8000/docs`

Проверка доступности:

```powershell
curl http://localhost:8000/health
```

## Миграции БД

Применить миграции:

```powershell
alembic upgrade head
```

Создать новую миграцию:

```powershell
alembic revision -m "describe change"
```

## Юзер-кейсы: HTTP запросы (URL + тело)

Ниже примеры, которые покрывают основные сценарии проекта.

### 1) Health-check

Метод и URL:
`GET http://localhost:8000/health`

Тело:
`нет`

### 2) Вопрос по документации (RAG)

Метод и URL:
`POST http://localhost:8000/ask`

Тело:

```json
{
  "user_id": "user-docs-1",
  "query": "Какие преимущества FastAPI?"
}
```

### 3) Создание задачи

Метод и URL:
`POST http://localhost:8000/ask`

Тело:

```json
{
  "user_id": "user-tasks-1",
  "query": "Создай задачу: Подготовить релиз 1.0"
}
```

Ожидаемо в ответе будет идентификатор формата `TSI-<число>`.

### 4) Добавление комментария к задаче

Метод и URL:
`POST http://localhost:8000/ask`

Тело:

```json
{
  "user_id": "user-tasks-1",
  "query": "Добавь комментарий к задаче TSI-1: Черновик готов, нужен ревью"
}
```

### 5) Продолжение диалога с тем же `user_id`

Метод и URL:
`POST http://localhost:8000/ask`

Тело:

```json
{
  "user_id": "user-docs-1",
  "query": "Расскажи это короче в 2 пунктах"
}
```

Сервис сохранит и использует историю сообщений этого пользователя.

## Примеры curl

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","query":"Что такое RAG?"}'
```

```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{"user_id":"demo-user","query":"Создай задачу: Подготовить релиз"}'
```

## Остановка

```powershell
docker compose down
```

С удалением volume:

```powershell
docker compose down -v
```
