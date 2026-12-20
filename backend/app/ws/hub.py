from fastapi import WebSocket


class ConnectionHub:
    def __init__(self) -> None:
        # room_code -> {player_id: WebSocket}
        self._connections: dict[str, dict[str, WebSocket]] = {}

    async def connect(self, room_code: str, player_id: str, ws: WebSocket) -> None:
        await ws.accept()
        room = self._connections.setdefault(room_code.upper(), {})
        room[player_id] = ws

    def disconnect(self, room_code: str, player_id: str) -> None:
        room = self._connections.get(room_code.upper())
        if room and player_id in room:
            del room[player_id]

    def connected_player_ids(self, room_code: str) -> list[str]:
        return list(self._connections.get(room_code.upper(), {}).keys())

    async def send_to_player(self, room_code: str, player_id: str, payload: dict) -> None:
        ws = self._connections.get(room_code.upper(), {}).get(player_id)
        if ws is not None:
            await ws.send_json(payload)