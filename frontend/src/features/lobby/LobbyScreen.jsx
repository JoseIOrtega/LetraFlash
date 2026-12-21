import { useState } from "react";
import { createRoom, joinRoom } from "../../api/roomsApi";

export function LobbyScreen({ initialRoomCode = "", onAuthenticated }) {
  const [mode, setMode] = useState(initialRoomCode ? "join" : "create");
  const [name, setName] = useState("");
  const [roomCode, setRoomCode] = useState(initialRoomCode);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    const cleanName = name.trim();
    const cleanCode = roomCode.trim().toUpperCase();

    if (!cleanName) {
      setError("Escribe tu nombre para entrar.");
      return;
    }
    if (mode === "join" && !cleanCode) {
      setError("Escribe el código de sala.");
      return;
    }

    setLoading(true);
    try {
      const creds =
        mode === "create"
          ? await createRoom(cleanName, 4)
          : await joinRoom(cleanCode, cleanName);

      onAuthenticated({
        roomCode: creds.room_code,
        playerId: creds.player_id,
        playerToken: creds.player_token,
        playerName: cleanName,
      });
    } catch (err) {
      setError(err.message || "No se pudo conectar a la sala.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card-panel">
      <div className="tabs">
        <button
          type="button"
          className={mode === "create" ? "tab active" : "tab"}
          onClick={() => { setMode("create"); setError(""); }}
        >
          Crear sala
        </button>
        <button
          type="button"
          className={mode === "join" ? "tab active" : "tab"}
          onClick={() => { setMode("join"); setError(""); }}
        >
          Unirme a Sala
        </button>
      </div>

      <form onSubmit={handleSubmit} className="stack">
        <label className="field">
          <span>Tu nombre</span>
          <input
            type="text"
            maxLength={24}
            placeholder="Ej. José"
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
        </label>

        {mode === "join" && (
          <label className="field">
            <span>Código de sala</span>
            <input
              type="text"
              inputMode="numeric"
              maxLength={4}
              placeholder="Ej. 0873"
              value={roomCode}
              onChange={(e) => setRoomCode(e.target.value.toUpperCase())}
            />
          </label>
        )}

        {error && <p className="alert error">{error}</p>}

        <button type="submit" className="btn primary" disabled={loading}>
          {loading ? "Conectando..." : mode === "create" ? "Crear partida" : "Entrar a la sala"}
        </button>
      </form>
    </div>
  );
}