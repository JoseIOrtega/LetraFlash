import asyncio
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
DISCONNECT_GRACE_SECONDS = 20

dictionary = InMemoryDictionary.from_file(DICT_PATH, length=4)
if not dictionary._words:
    raise RuntimeError(f"El diccionario en {DICT_PATH} no contiene palabras válidas.")

print(f"Diccionario cargado: {len(dictionary._words)} palabras desde {DICT_PATH}")

repo = InMemoryRoomRepository()
engine = GameEngine(dictionary)
room_manager = RoomManager(repo=repo, engine=engine)
hub = ConnectionHub()
disconnect_tasks: dict[tuple[str, str], asyncio.Task] = {}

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


def _cancel_disconnect_timer(room_code: str, player_id: str) -> None:
    key = (room_code, player_id)
    task = disconnect_tasks.pop(key, None)
    if task and not task.done():
        task.cancel()


async def broadcast_room_views(room_code: str) -> None:
    state = repo.get(room_code)
    if state is None:
        return

    active_ids = {p.id for p in state.players}
    for pid in list(hub.connected_player_ids(room_code)):
        if pid not in active_ids:
            hub.disconnect(room_code, pid)
            continue
        view = room_manager.build_player_view(room_code, pid)
        await hub.send_to_player(room_code, pid, {"type": "state", "data": view.model_dump()})


async def _remove_after_grace(room_code: str, player_id: str, delay: float) -> None:
    key = (room_code, player_id)
    try:
        await asyncio.sleep(delay)
        if player_id in hub.connected_player_ids(room_code):
            return
        room_manager.leave_room(room_code, player_id)
        await broadcast_room_views(room_code)
    except asyncio.CancelledError:
        pass
    finally:
        disconnect_tasks.pop(key, None)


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

    state = repo.get(code)
    if state is None or all(p.id != player_id for p in state.players):
        await websocket.close(code=4004, reason="Jugador no pertenece a la sala.")
        return

    _cancel_disconnect_timer(code, player_id)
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
        current_state = repo.get(code)
        delay = 0.0 if (current_state and current_state.status.value == "waiting") else DISCONNECT_GRACE_SECONDS
        _cancel_disconnect_timer(code, player_id)
        disconnect_tasks[(code, player_id)] = asyncio.create_task(
            _remove_after_grace(code, player_id, delay)
        )