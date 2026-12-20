import secrets
import uuid
from app.domain.engine import GameEngine
from app.domain.models import DomainError, GameState, Player
from app.rooms.schemas import CardOut, GameViewOut, PlayerPublicOut
from app.storage.base import RoomRepository


class RoomManager:
    def __init__(self, repo: RoomRepository, engine: GameEngine) -> None:
        self.repo = repo
        self.engine = engine
        # token -> (room_code, player_id)
        self._tokens: dict[str, tuple[str, str]] = {}

    def create_room(self, host_name: str, word_length: int = 4) -> tuple[str, str, str]:
        code = self._generate_numeric_code(digits=4)
        host = Player(id=uuid.uuid4().hex[:8], name=host_name.strip())
        state = GameState(room_code=code, word_length=word_length, players=[host])
        self.repo.save(state)
        token = self._issue_token(code, host.id)
        return code, host.id, token

    def _generate_numeric_code(self, digits: int = 4) -> str:
        upper = 10**digits
        for _ in range(100):
            candidate = f"{secrets.randbelow(upper):0{digits}d}"
            if not self.repo.exists(candidate):
                return candidate
        raise DomainError("No hay códigos de sala disponibles en este momento.")

    def join_room(self, room_code: str, player_name: str) -> tuple[str, str, str]:
        state = self._get_or_fail(room_code)
        if state.status != "waiting":
            raise DomainError("La partida ya comenzó; no pueden entrar nuevos jugadores.")
        player = Player(id=uuid.uuid4().hex[:8], name=player_name.strip())
        state.players.append(player)
        self.repo.save(state)
        token = self._issue_token(state.room_code, player.id)
        return state.room_code, player.id, token

    def authenticate(self, room_code: str, token: str) -> str:
        entry = self._tokens.get(token)
        if not entry or entry[0] != room_code.upper():
            raise DomainError("Token de jugador inválido para esta sala.")
        return entry[1]

    def leave_room(self, room_code: str, player_id: str) -> GameState | None:
        code = room_code.upper()
        state = self.repo.get(code)
        if state is None:
            self._revoke_player_tokens(code, player_id)
            return None

        self.engine.remove_player(state, player_id)
        self._revoke_player_tokens(code, player_id)

        if len(state.players) == 0:
            self.repo.delete(code)
            return None

        self.repo.save(state)
        return state

    def build_player_view(self, room_code: str, player_id: str) -> GameViewOut:
        state = self._get_or_fail(room_code)
        me = next((p for p in state.players if p.id == player_id), None)
        if me is None:
            raise DomainError("Jugador no pertenece a la sala.")

        current_id = state.current_player.id if state.players and state.status == "playing" else None
        players_out = [
            PlayerPublicOut(
                id=p.id,
                name=p.name,
                card_count=len(p.hand),
                is_turn=(p.id == current_id),
            )
            for p in state.players
        ]

        return GameViewOut(
            room_code=state.room_code,
            status=state.status.value,
            word_length=state.word_length,
            board=state.board,
            current_word=state.current_word,
            deck_count=len(state.deck),
            winner_id=state.winner_id,
            history=state.history,
            players=players_out,
            you_id=me.id,
            your_hand=[CardOut(id=c.id, letter=c.letter) for c in me.hand],
        )

    def _revoke_player_tokens(self, room_code: str, player_id: str) -> None:
        to_delete = [
            tok for tok, (code, pid) in self._tokens.items()
            if code == room_code and pid == player_id
        ]
        for tok in to_delete:
            del self._tokens[tok]

    def _issue_token(self, room_code: str, player_id: str) -> str:
        token = secrets.token_urlsafe(24)
        self._tokens[token] = (room_code.upper(), player_id)
        return token

    def _get_or_fail(self, room_code: str) -> GameState:
        state = self.repo.get(room_code)
        if state is None:
            raise DomainError("Sala no encontrada.")
        return state