import pytest
from app import app

@pytest.fixture
def client(tmp_path):
    app.config.update(DATABASE=str(tmp_path / "test.db"),
                      USERNAME="admin", PASSWORD="test-only")
    client = app.test_client()
    client.post("/login", data={"username": "admin", "password": "test-only"})
    return client

def test_login_required():
    assert app.test_client().get("/").status_code == 302

def test_add_task(client):
    client.post("/add", data={"title": "Write report"})
    assert b"Write report" in client.get("/").data

def test_dashboard(client):
    client.post("/add", data={"title": "Demo"})
    assert b"Total: 1" in client.get("/dashboard").data

def test_clear_completed(client):
    client.post("/add", data={"title": "Old task"})
    client.post("/toggle/1")
    client.post("/clear")
    assert b"Old task" not in client.get("/").data