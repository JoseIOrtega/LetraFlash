export function PlayerHand({ cards, selectedCardId, onSelectCard, disabled }) {
  return (
    <div className="hand-section">
      <div className="hand-header">
        <span>Tus cartas ({cards.length})</span>
      </div>
      <div className="hand-grid">
        {cards.map((card) => {
          const isSelected = card.id === selectedCardId;
          return (
            <button
              key={card.id}
              type="button"
              disabled={disabled}
              onClick={() => onSelectCard(isSelected ? null : card)}
              className={`hand-card ${isSelected ? "selected" : ""}`}
            >
              {card.letter}
            </button>
          );
        })}
      </div>
    </div>
  );
}