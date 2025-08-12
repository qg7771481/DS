from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from typing import List
import bleach

from auth import create_access_token, verify_token, authenticate_user

app = FastAPI()

active_connections: dict[str, WebSocket] = {}

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    username = form_data.username
    password = form_data.password
    if not authenticate_user(username, password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Невірне ім'я або пароль")
    token = create_access_token({"sub": username})
    return {"access_token": token, "token_type": "bearer"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str):
    username = verify_token(token)
    if username is None:
        await websocket.close()
        return

    await websocket.accept()
    active_connections[username] = websocket

    try:
        while True:
            data = await websocket.receive_text()
            safe_text = bleach.clean(data)
            for user, connection in active_connections.items():
                if connection != websocket:
                    await connection.send_text(f"{username}: {safe_text}")
    except WebSocketDisconnect:
        del active_connections[username]
