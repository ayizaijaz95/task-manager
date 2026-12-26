from app import app

def test_add_task(tmp_path):
    app.config["DATABASE"] = str(tmp_path / "test.db")
    client = app.test_client()
    client.post("/add", data={"title": "Write report"})
    assert b"Write report" in client.get("/").data

def test_dashboard(tmp_path):
    app.config["DATABASE"] = str(tmp_path / "test.db")
    client = app.test_client()
    client.post("/add", data={"title": "Demo"})
    assert b"Total: 1" in client.get("/dashboard").data