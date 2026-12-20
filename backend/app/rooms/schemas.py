from typing import Literal
from pydantic import BaseModel, Field


class CreateRoomRequest(BaseModel):
    host_name: str = Field(min_length=1, max_length=24)
    word_length: int = Field(default=4, ge=3, le=6)


class JoinRoomRequest(BaseModel):
    player_name: str = Field(min_length=1, max_length=24)


class RoomCredentialsResponse(BaseModel):
    room_code: str
    player_id: str
    player_token: str


class CardOut(BaseModel):
    id: str
    letter: str


class PlayerPublicOut(BaseModel):
    id: str
    name: str
    card_count: int
    is_turn: bool


class GameViewOut(BaseModel):
    room_code: str
    status: str
    word_length: int
    board: list[str]
    current_word: str
    deck_count: int
    winner_id: str | None
    history: list[str]
    players: list[PlayerPublicOut]
    you_id: str
    your_hand: list[CardOut]


class WsActionIn(BaseModel):
    action: Literal["start_game", "play_card", "draw_or_pass"]
    initial_word: str | None = None
    card_id: str | None = None
    position: int | None = None