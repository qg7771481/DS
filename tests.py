import pytest
from fastapi.testclient import TestClient
from main import app
import json

client = TestClient(app)

def test_login_and_websocket():
    response = client.post("/token", data={"username": "user1", "password": "password1"})
    assert response.status_code == 200
    token = response.json()["access_token"]

    with client.websocket_connect(f"/ws?token={token}") as websocket1:
        websocket1.send_text("Привіт усім!")

        response2 = client.post("/token", data={"username": "user2", "password": "password2"})
        token2 = response2.json()["access_token"]

        with client.websocket_connect(f"/ws?token={token2}") as websocket2:
            data = websocket2.receive_text()
            assert "user1: Привіт усім!" in data

