# Diary API

Лёгкий веб-API на FastAPI для заметок/записей.

Запуск локально (виртуальное окружение):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Запуск через Docker и Docker Compose:

```bash
# собрать и запустить (создаст postgres и api)
docker compose up --build

# подождать, пока postgres станет healthy, затем открыть http://localhost:8000
```

Примеры запросов

Ниже примеры curl и httpie для основных операций. По умолчанию сервис доступен по адресу http://localhost:8000

1) Создать запись

curl:

```bash
curl -s -X POST http://localhost:8000/api/v1/entries/ \
  -H "Content-Type: application/json" \
  -d '{"title": "Планы", "content": "Сделать задачи"}'
```

httpie:

```bash
http POST http://localhost:8000/api/v1/entries/ title="Планы" content="Сделать задачи"
```

2) Получить список записей (пагинация / фильтры / поиск)

curl:

```bash
curl -s "http://localhost:8000/api/v1/entries/?page=1&page_size=10"
```

httpie:

```bash
http GET "http://localhost:8000/api/v1/entries/?page=1&page_size=10"
```

3) Получить запись по id

curl:

```bash
curl -s http://localhost:8000/api/v1/entries/1
```

httpie:

```bash
http GET http://localhost:8000/api/v1/entries/1
```

4) Обновить запись (PATCH)

curl:

```bash
curl -s -X PATCH http://localhost:8000/api/v1/entries/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Новый заголовок"}'
```

httpie:

```bash
http PATCH http://localhost:8000/api/v1/entries/1 title="Новый заголовок"
```

5) Отметить запись выполненной / невыполненной

curl:

```bash
curl -s -X PATCH "http://localhost:8000/api/v1/entries/1/done?is_done=true"
```

httpie:

```bash
http PATCH "http://localhost:8000/api/v1/entries/1/done" is_done:=true
```

6) Удалить запись

curl:

```bash
curl -s -X DELETE http://localhost:8000/api/v1/entries/1
```

httpie:

```bash
http DELETE http://localhost:8000/api/v1/entries/1
```

Замечания:
- Для удобной отладки установите `httpie` (`pip install httpie`).
- Swagger UI доступен на /docs, OpenAPI на /openapi.json.

Замечания:
- `Dockerfile` использует `libpq-dev` в образе для корректной сборки psycopg2 при необходимости.
- По умолчанию `docker-compose.yml` запускает `uvicorn` с `--reload` (удобно для разработки). Для продакшена рекомендуем заменить команду на `gunicorn`/`uvicorn` с `--workers` и убрать `--reload`.
- Для фиксации версий зависимостей используйте `pip freeze > requirements.lock`.
