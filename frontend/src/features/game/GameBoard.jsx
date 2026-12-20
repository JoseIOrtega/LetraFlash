export function GameBoard({ board, canPlay, selectedCard, onSelectSlot, history }) {
  return (
    <div className="board-section">
      <p className="hint">
        {canPlay
          ? selectedCard
            ? `Toca la letra que quieres reemplazar por "${selectedCard.letter}"`
            : "Selecciona una carta abajo y luego toca una casilla"
          : "Esperando el turno del rival..."}
      </p>

      <div className="word-slots">
        {board.map((letter, idx) => (
          <button
            key={idx}
            type="button"
            disabled={!canPlay || !selectedCard}
            onClick={() => onSelectSlot(idx)}
            className={`slot-tile ${canPlay && selectedCard ? "targetable" : ""}`}
          >
            {letter}
          </button>
        ))}
      </div>

      {history.length > 1 && (
        <div className="history-strip">
          Últimas: {history.slice(-4).join(" → ")}
        </div>
      )}
    </div>
  );
}