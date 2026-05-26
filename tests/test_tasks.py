from tests.conftest import auth


def make_task(client, user_id=10, **overrides):
    body = {
        "title": "Подготовить тесты",
        "description": "Описание",
        "status": "todo",
        "priority": 4,
    }
    body.update(overrides)
    return client.post("/tasks", json=body, headers=auth(user_id))


def test_create_task(client):
    r = make_task(client)
    assert r.status_code == 201
    data = r.json()
    assert data["id"] == 1
    assert data["title"] == "Подготовить тесты"
    assert data["owner_id"] == 10


def test_create_short_title_422(client):
    r = make_task(client, title="ab")
    assert r.status_code == 422


def test_missing_header_401(client):
    r = client.post("/tasks", json={"title": "Hello world", "priority": 2})
    assert r.status_code == 401


def test_invalid_header_401(client):
    r = client.post(
        "/tasks",
        json={"title": "Hello world", "priority": 2},
        headers={"X-User-Id": "abc"},
    )
    assert r.status_code == 401


def test_user_sees_only_own_tasks(client):
    make_task(client, user_id=10)
    make_task(client, user_id=20)
    r = client.get("/tasks", headers=auth(10))
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 1
    assert data[0]["owner_id"] == 10


def test_filter_by_status_and_priority(client):
    make_task(client, status="todo", priority=2)
    make_task(client, status="done", priority=5)
    make_task(client, status="done", priority=1)

    r = client.get("/tasks", params={"status": "done"}, headers=auth(10))
    assert {t["status"] for t in r.json()} == {"done"}
    assert len(r.json()) == 2

    r = client.get("/tasks", params={"min_priority": 3}, headers=auth(10))
    assert all(t["priority"] >= 3 for t in r.json())
    assert len(r.json()) == 1


def test_update_status(client):
    tid = make_task(client).json()["id"]
    r = client.patch(f"/tasks/{tid}/status", json={"status": "done"}, headers=auth(10))
    assert r.status_code == 200
    assert r.json()["status"] == "done"


def test_get_foreign_or_missing_404(client):
    tid = make_task(client, user_id=10).json()["id"]
    # foreign
    assert client.get(f"/tasks/{tid}", headers=auth(99)).status_code == 404
    # missing
    assert client.get("/tasks/9999", headers=auth(10)).status_code == 404


def test_delete_task(client):
    tid = make_task(client).json()["id"]
    r = client.delete(f"/tasks/{tid}", headers=auth(10))
    assert r.status_code == 204
    assert client.get(f"/tasks/{tid}", headers=auth(10)).status_code == 404
