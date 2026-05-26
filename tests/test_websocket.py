def test_connect_with_username(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        join = ws.receive_json()
        assert join["type"] == "system"
        assert join["username"] == "alice"
    r = client.get("/rooms/python/users")
    assert r.json()["users"] == []


def test_missing_username_closes(client):
    import pytest
    from starlette.websockets import WebSocketDisconnect

    with pytest.raises(WebSocketDisconnect) as exc:
        with client.websocket_connect("/ws/rooms/python?username=%20%20") as ws:
            ws.receive_json()
    assert exc.value.code == 1008


def test_send_and_receive(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join event
        ws.send_json({"type": "message", "text": "Всем привет"})
        msg = ws.receive_json()
        assert msg == {
            "type": "message",
            "room_id": "python",
            "username": "alice",
            "text": "Всем привет",
        }


def test_two_clients_same_room(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as a:
        a.receive_json()  # alice join
        with client.websocket_connect("/ws/rooms/python?username=bob") as b:
            a.receive_json()  # bob join broadcast to alice
            b.receive_json()  # bob join broadcast to bob
            b.send_json({"type": "message", "text": "hi"})
            assert a.receive_json()["text"] == "hi"
            assert b.receive_json()["text"] == "hi"


def test_rooms_isolated(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as a:
        a.receive_json()
        with client.websocket_connect("/ws/rooms/golang?username=bob") as b:
            b.receive_json()
            b.send_json({"type": "message", "text": "secret"})
            got = b.receive_json()
            assert got["text"] == "secret"
            # alice in another room: only her own join event pending, no bob message
            # send a probe in alice's room and ensure next msg is the probe, not "secret"
            a.send_json({"type": "message", "text": "probe"})
            assert a.receive_json()["text"] == "probe"


def test_too_long_message(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()  # join
        ws.send_json({"type": "message", "text": "x" * 301})
        err = ws.receive_json()
        assert err == {"type": "error", "detail": "Message is too long"}


def test_user_removed_after_disconnect(client):
    with client.websocket_connect("/ws/rooms/python?username=alice") as ws:
        ws.receive_json()
        assert client.get("/rooms/python/users").json()["users"] == ["alice"]
    assert client.get("/rooms/python/users").json()["users"] == []
