# Tasks & Rooms API

FastAPI-приложение: REST API задач, WebSocket-комнаты чата, внедрение зависимостей и проверка прав доступа.

## Структура

```
app/
  main.py            # точка входа, /health
  dependencies.py    # get_current_user, require_admin, get_storage
  schemas.py         # Pydantic-модели
  storage.py         # in-memory хранилище задач
  room_manager.py    # RoomManager для WebSocket-комнат
  routers/
    tasks.py         # /tasks
    users.py         # /users
    admin.py         # /admin
    ws.py            # /ws/rooms/{room_id}, /rooms/{room_id}/users
tests/
  test_tasks.py
  test_health.py
  test_websocket.py
  test_dependencies_and_routing.py
Dockerfile
docker-compose.yml
.dockerignore
requirements.txt
```

## Локальный запуск

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger UI: http://localhost:8000/docs

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
curl http://localhost:8000/tasks -H "X-User-Id: 10"   # []
curl http://localhost:8000/health                      # {"status":"ok","env":"docker"}
```

## Авторизация

Все маршруты `/tasks`, `/users`, `/admin` требуют заголовки:

```
X-User-Id: 10
X-User-Role: user   # или admin
```

Без `X-User-Id` или при невалидном значении — `401`. Роль не `admin` на `/admin/*` — `403`.

## WebSocket

```
/ws/rooms/{room_id}?username=alice
```

Пустой/отсутствующий `username` → закрытие с кодом `1008`. Сообщение длиннее 300 символов → событие `error`.
