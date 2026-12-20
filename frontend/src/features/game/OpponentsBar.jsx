export function OpponentsBar({ players, youId }) {
  return (
    <div className="players-bar">
      {players.map((p) => (
        <div
          key={p.id}
          className={`player-chip ${p.is_turn ? "turn" : ""} ${p.id === youId ? "me" : ""}`}
        >
          <span className="player-name">
            {p.name} {p.id === youId ? "(Tú)" : ""}
          </span>
          <span className="card-badge">{p.card_count} cartas</span>
        </div>
      ))}
    </div>
  );
}