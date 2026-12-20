from app.domain.models import GameState


class InMemoryRoomRepository:
    def __init__(self) -> None:
        self._rooms: dict[str, GameState] = {}

    def save(self, state: GameState) -> None:
        self._rooms[state.room_code.upper()] = state

    def get(self, room_code: str) -> GameState | None:
        return self._rooms.get(room_code.upper())

    def exists(self, room_code: str) -> bool:
        return room_code.upper() in self._rooms

    def delete(self, room_code: str) -> None:
        self._rooms.pop(room_code.upper(), None)