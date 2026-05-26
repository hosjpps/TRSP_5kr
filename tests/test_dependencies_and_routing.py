from tests.conftest import auth


def make_task(client, user_id, **overrides):
    body = {"title": "Some task", "status": "todo", "priority": 3}
    body.update(overrides)
    return client.post("/tasks", json=body, headers=auth(user_id))


def test_users_me(client):
    r = client.get("/users/me", headers=auth(10, role="user"))
    assert r.status_code == 200
    assert r.json() == {"id": 10, "role": "user"}


def test_no_header_401(client):
    assert client.get("/users/me").status_code == 401


def test_user_forbidden_admin_stats(client):
    r = client.get("/admin/stats", headers=auth(10, role="user"))
    assert r.status_code == 403


def test_admin_stats(client):
    make_task(client, 10, status="todo")
    make_task(client, 20, status="done")
    make_task(client, 30, status="in_progress")
    r = client.get("/admin/stats", headers=auth(1, role="admin"))
    assert r.status_code == 200
    data = r.json()
    assert data["total_tasks"] == 3
    assert data["by_status"] == {"todo": 1, "in_progress": 1, "done": 1}


def test_user_cannot_delete_foreign_task(client):
    tid = make_task(client, 10).json()["id"]
    r = client.delete(f"/tasks/{tid}", headers=auth(99, role="user"))
    assert r.status_code == 404


def test_admin_can_delete_foreign_task(client):
    tid = make_task(client, 10).json()["id"]
    r = client.delete(f"/admin/tasks/{tid}", headers=auth(1, role="admin"))
    assert r.status_code == 204
    assert client.get(f"/tasks/{tid}", headers=auth(10)).status_code == 404


def test_openapi_tags_grouped(client):
    spec = client.get("/openapi.json").json()
    tags = {t for path in spec["paths"].values() for op in path.values() for t in op.get("tags", [])}
    assert {"tasks", "users", "admin"}.issubset(tags)
