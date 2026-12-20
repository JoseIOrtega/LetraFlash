import pytest
from app.domain.dictionary import InMemoryDictionary
from app.domain.engine import GameEngine
from app.domain.models import Card, DomainError, GameState, GameStatus, Player


def test_full_turn_and_win():
    dictionary = InMemoryDictionary({"CASA", "COSA", "ROSA"})
    engine = GameEngine(dictionary)

    p1 = Player(id="p1", name="Ana")
    p2 = Player(id="p2", name="Luis")
    state = GameState(room_code="SLAM-01", players=[p1, p2])

    engine.start_game(state, initial_word="CASA", hand_size=2)
    # Forzamos manos controladas para probar jugada y victoria
    p1.hand = [Card(id="c1", letter="O"), Card(id="c2", letter="R")]
    p2.hand = [Card(id="c3", letter="R")]

    engine.play_card(state, player_id="p1", card_id="c1", position=1)
    assert state.current_word == "COSA"
    assert state.current_player.id == "p2"

    engine.play_card(state, player_id="p2", card_id="c3", position=0)
    assert state.current_word == "ROSA"
    assert state.status == GameStatus.FINISHED
    assert state.winner_id == "p2"


def test_rejects_invalid_word():
    dictionary = InMemoryDictionary({"CASA"})
    engine = GameEngine(dictionary)
    p1 = Player(id="p1", name="Ana")
    p2 = Player(id="p2", name="Luis")
    state = GameState(room_code="SLAM-01", players=[p1, p2])

    engine.start_game(state, initial_word="CASA", hand_size=1)
    p1.hand = [Card(id="c1", letter="Z")]

    with pytest.raises(DomainError):
        engine.play_card(state, player_id="p1", card_id="c1", position=0)