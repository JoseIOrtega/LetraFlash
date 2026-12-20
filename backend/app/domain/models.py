from dataclasses import dataclass, field
from enum import Enum


class GameStatus(str, Enum):
    WAITING = "waiting"
    PLAYING = "playing"
    FINISHED = "finished"


class DomainError(Exception):
    """Error controlado de reglas del juego."""


@dataclass(frozen=True)
class Card:
    id: str
    letter: str  # Siempre mayúscula, 1 carácter (ej. "A", "Ñ")


@dataclass
class Player:
    id: str
    name: str
    hand: list[Card] = field(default_factory=list)


@dataclass
class GameState:
    room_code: str
    word_length: int = 4
    status: GameStatus = GameStatus.WAITING
    board: list[str] = field(default_factory=list)  # Ej: ["C", "A", "S", "A"]
    deck: list[Card] = field(default_factory=list)
    players: list[Player] = field(default_factory=list)
    turn_index: int = 0
    winner_id: str | None = None
    history: list[str] = field(default_factory=list)

    @property
    def current_word(self) -> str:
        return "".join(self.board)

    @property
    def current_player(self) -> Player:
        return self.players[self.turn_index]