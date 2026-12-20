import random
import uuid
from .dictionary import WordDictionary
from .models import Card, DomainError, GameState, GameStatus, Player

# Distribución base en español (60 cartas)
LETTER_DISTRIBUTION: dict[str, int] = {
    "A": 6, "E": 6, "O": 5, "I": 4, "U": 3,
    "S": 4, "R": 4, "N": 4, "L": 4, "T": 3,
    "C": 3, "D": 3, "M": 2, "P": 2, "B": 2,
    "G": 1, "V": 1, "F": 1, "J": 1, "Z": 1,
}
DECK_SIZE = sum(LETTER_DISTRIBUTION.values())


class GameEngine:
    def __init__(self, dictionary: WordDictionary):
        self.dictionary = dictionary

    def build_deck(self, rng: random.Random | None = None) -> list[Card]:
        rand = rng or random.Random()
        cards = [
            Card(id=uuid.uuid4().hex[:8], letter=letter)
            for letter, count in LETTER_DISTRIBUTION.items()
            for _ in range(count)
        ]
        rand.shuffle(cards)
        return cards

    def start_game(
        self,
        state: GameState,
        initial_word: str,
        hand_size: int = 7,
        max_players: int | None = 6,
        rng: random.Random | None = None,
    ) -> GameState:
        word = initial_word.strip().upper()
        if state.status != GameStatus.WAITING:
            raise DomainError("La partida ya fue iniciada.")
        if len(state.players) < 2:
            raise DomainError("Se necesitan al menos 2 jugadores.")
        if max_players is not None and len(state.players) > max_players:
            raise DomainError(f"Máximo {max_players} jugadores permitidos.")
        if len(word) != state.word_length:
            raise DomainError(f"La palabra inicial debe tener {state.word_length} letras.")
        if not self.dictionary.is_valid(word):
            raise DomainError(f"La palabra '{word}' no existe en el diccionario.")

        state.deck = self.build_deck(rng)
        total_needed = len(state.players) * hand_size
        if len(state.deck) < total_needed:
            raise DomainError("No hay suficientes cartas en el mazo para repartir.")

        for player in state.players:
            player.hand = [state.deck.pop() for _ in range(hand_size)]

        state.board = list(word)
        state.history = [word]
        state.turn_index = 0
        state.status = GameStatus.PLAYING
        return state

    def play_card(
        self, state: GameState, player_id: str, card_id: str, position: int
    ) -> GameState:
        self._assert_turn(state, player_id)

        if not (0 <= position < state.word_length):
            raise DomainError("Posición inválida en el tablero.")

        player = state.current_player
        card = next((c for c in player.hand if c.id == card_id), None)
        if card is None:
            raise DomainError("La carta no pertenece al jugador.")

        if state.board[position] == card.letter:
            raise DomainError("Debes cambiar la letra por una diferente.")

        candidate = list(state.board)
        candidate[position] = card.letter
        new_word = "".join(candidate)

        if not self.dictionary.is_valid(new_word):
            raise DomainError(f"'{new_word}' no es una palabra válida.")

        # Aplicar jugada
        player.hand = [c for c in player.hand if c.id != card_id]
        state.board = candidate
        state.history.append(new_word)

        # Verificar victoria
        if len(player.hand) == 0:
            state.status = GameStatus.FINISHED
            state.winner_id = player.id
            return state

        self._advance_turn(state)
        return state

    def draw_or_pass(self, state: GameState, player_id: str) -> GameState:
        self._assert_turn(state, player_id)
        player = state.current_player

        if state.deck:
            player.hand.append(state.deck.pop())

        self._advance_turn(state)
        return state

    def remove_player(
        self,
        state: GameState,
        player_id: str,
        rng: random.Random | None = None,
    ) -> GameState:
        idx = next((i for i, p in enumerate(state.players) if p.id == player_id), None)
        if idx is None:
            return state

        leaving_player = state.players[idx]
        was_current_turn = (
            state.status == GameStatus.PLAYING and state.turn_index == idx
        )

        # Devolver cartas al mazo y barajar
        if leaving_player.hand:
            state.deck.extend(leaving_player.hand)
            leaving_player.hand = []
            (rng or random.Random()).shuffle(state.deck)

        state.players.pop(idx)

        if state.status == GameStatus.PLAYING:
            if len(state.players) == 1:
                state.status = GameStatus.FINISHED
                state.winner_id = state.players[0].id
                state.turn_index = 0
                return state

            if len(state.players) == 0:
                state.status = GameStatus.FINISHED
                state.turn_index = 0
                return state

            if idx < state.turn_index:
                state.turn_index -= 1
            elif was_current_turn:
                state.turn_index %= len(state.players)
        else:
            state.turn_index = 0

        return state

    def _assert_turn(self, state: GameState, player_id: str) -> None:
        if state.status != GameStatus.PLAYING:
            raise DomainError("La partida no está en curso.")
        if state.current_player.id != player_id:
            raise DomainError("No es tu turno.")

    def _advance_turn(self, state: GameState) -> None:
        state.turn_index = (state.turn_index + 1) % len(state.players)