from fastapi import FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError
from pathlib import Path

from app.api.routes_rooms import get_room_manager, router as rooms_router
from app.domain.dictionary import InMemoryDictionary
from app.domain.engine import GameEngine
from app.domain.models import DomainError
from app.rooms.manager import RoomManager
from app.rooms.schemas import WsActionIn
from app.storage.memory_repo import InMemoryRoomRepository
from app.ws.hub import ConnectionHub

DICT_PATH = Path(__file__).resolve().parent / "api" / "data" / "palabras_4.txt"

dictionary = InMemoryDictionary.from_file(DICT_PATH, length=4)
if not dictionary._words:
    raise RuntimeError(f"El diccionario en {DICT_PATH} no contiene palabras válidas.")

print(f"Diccionario cargado: {len(dictionary._words)} palabras desde {DICT_PATH}")

repo = InMemoryRoomRepository()
engine = GameEngine(dictionary)
room_manager = RoomManager(repo=repo, engine=engine)
hub = ConnectionHub()

app = FastAPI(title="LetraFlash API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción restringiremos al dominio del frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.dependency_overrides[get_room_manager] = lambda: room_manager
app.include_router(rooms_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


async def broadcast_room_views(room_code: str) -> None:
    for pid in hub.connected_player_ids(room_code):
        view = room_manager.build_player_view(room_code, pid)
        await hub.send_to_player(room_code, pid, {"type": "state", "data": view.model_dump()})


@app.websocket("/ws/{room_code}")
async def room_websocket(
    websocket: WebSocket,
    room_code: str,
    token: str = Query(...),
) -> None:
    code = room_code.upper()
    try:
        player_id = room_manager.authenticate(code, token)
    except DomainError as exc:
        await websocket.close(code=4001, reason=str(exc))
        return

    await hub.connect(code, player_id, websocket)
    await broadcast_room_views(code)

    try:
        while True:
            raw = await websocket.receive_json()
            try:
                cmd = WsActionIn.model_validate(raw)
                state = repo.get(code)
                if state is None:
                    raise DomainError("Sala no encontrada.")

                if cmd.action == "start_game":
                    if not cmd.initial_word:
                        raise DomainError("Debes enviar initial_word.")
                    engine.start_game(state, initial_word=cmd.initial_word)
                elif cmd.action == "play_card":
                    if cmd.card_id is None or cmd.position is None:
                        raise DomainError("Debes enviar card_id y position.")
                    engine.play_card(state, player_id, cmd.card_id, cmd.position)
                elif cmd.action == "draw_or_pass":
                    engine.draw_or_pass(state, player_id)

                repo.save(state)
                await broadcast_room_views(code)

            except (DomainError, ValidationError) as exc:
                await websocket.send_json({"type": "error", "detail": str(exc)})
    except WebSocketDisconnect:
        hub.disconnect(code, player_id)