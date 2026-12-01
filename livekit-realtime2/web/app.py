import os
import secrets

from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from livekit import api

load_dotenv()

app = FastAPI(title="LiveKit microphone test")


@app.get("/")
async def index() -> FileResponse:
    return FileResponse("static/index.html")


@app.get("/token")
async def token(
    room: str = Query(default="teste-microfone", min_length=1, max_length=100),
    identity: str | None = Query(default=None, max_length=100),
) -> dict[str, str]:
    api_key = os.environ["LIVEKIT_API_KEY"]
    api_secret = os.environ["LIVEKIT_API_SECRET"]
    public_url = os.getenv("PUBLIC_LIVEKIT_URL", "ws://localhost:7880")

    participant_identity = identity or f"usuario-{secrets.token_hex(4)}"

    access_token = (
        api.AccessToken(api_key, api_secret)
        .with_identity(participant_identity)
        .with_name("Usuário do microfone")
        .with_grants(
            api.VideoGrants(
                room_join=True,
                room=room,
                can_publish=True,
                can_subscribe=True,
            )
        )
    )

    return {
        "token": access_token.to_jwt(),
        "url": public_url,
        "room": room,
        "identity": participant_identity,
    }


@app.get("/health")
async def health() -> dict[str, bool]:
    return {"ok": True}
