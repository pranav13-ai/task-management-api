from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_task_lifecycle():
    created = client.post("/tasks", json={"title": "Prepare interview"})
    assert created.status_code == 201
    task_id = created.json()["id"]

    fetched = client.get(f"/tasks/{task_id}")
    assert fetched.status_code == 200
    assert fetched.json()["status"] == "todo"

    updated = client.put(
        f"/tasks/{task_id}", json={"title": "Prepare interview", "status": "done"}
    )
    assert updated.json()["status"] == "done"

    deleted = client.delete(f"/tasks/{task_id}")
    assert deleted.status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404
