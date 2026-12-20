import { useEffect, useRef, useState } from "react";
import { createRoomSocket } from "./ws/roomSocket";
import { clearSession, loadSession, saveSession } from "./state/sessionStorage";
import { LobbyScreen } from "./features/lobby/LobbyScreen";
import { OpponentsBar } from "./features/game/OpponentsBar";
import { GameBoard } from "./features/game/GameBoard";
import { PlayerHand } from "./features/game/PlayerHand";
import "./App.css";

const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

function getRoomFromUrl() {
  const params = new URLSearchParams(window.location.search);
  return (params.get("room") || "").toUpperCase();
}

async function copyTextSafe(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }

  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.setAttribute("readonly", "");
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  document.body.appendChild(textarea);
  textarea.select();
  const ok = document.execCommand("copy");
  document.body.removeChild(textarea);
  if (!ok) {
    throw new Error("Copy failed");
  }
}

export default function App() {
  const urlRoom = getRoomFromUrl();
  const [session, setSession] = useState(() => (urlRoom ? loadSession(urlRoom) : null));
  const [gameState, setGameState] = useState(null);
  const [wsStatus, setWsStatus] = useState("disconnected");
  const [selectedCard, setSelectedCard] = useState(null);
  const [initialWord, setInitialWord] = useState("CASA");
  const [feedback, setFeedback] = useState("");
  const socketRef = useRef(null);

  const handleAuthenticated = (creds) => {
    saveSession(creds.roomCode, creds);
    const nextUrl = `${window.location.pathname}?room=${creds.roomCode}`;
    window.history.replaceState({}, "", nextUrl);
    setSession(creds);
    setFeedback("");
  };

  useEffect(() => {
    if (!session) return;

    const client = createRoomSocket({
      roomCode: session.roomCode,
      token: session.playerToken,
      onStatus: setWsStatus,
      onMessage: (msg) => {
        if (msg.type === "state") {
          setGameState(msg.data);
          setSelectedCard(null);
          setFeedback("");
        } else if (msg.type === "error") {
          setFeedback(msg.detail || "Jugada no válida.");
        }
      },
    });

    socketRef.current = client;
    return () => client.close();
  }, [session]);

  const handleCopyCode = async () => {
    const code = String(session?.roomCode || "").trim();
    if (!code) return;

    try {
      await copyTextSafe(code);
      setFeedback(`Código copiado: ${code}`);
    } catch {
      setFeedback(`Código de sala: ${code}`);
    }
  };

  const handleLeaveRoom = async () => {
    const currentSession = session;
    if (currentSession) {
      clearSession(currentSession.roomCode);
      try {
        await fetch(`${API_BASE}/rooms/${currentSession.roomCode}/leave`, {
          method: "POST",
          headers: { "X-Player-Token": currentSession.playerToken },
        });
      } catch {
        // Si no hay conexión, el servidor aplicará la gracia al cerrar el socket
      }
    }
    socketRef.current?.close();
    setSession(null);
    setGameState(null);
    window.history.replaceState({}, "", window.location.pathname);
  };

  if (!session) {
    return (
      <main className="app-shell">
        <header className="top-bar">
          <h1>LetraFlash</h1>
          <span className="subtitle">Selecciona una de las dos opciones:</span>
        </header>
        <LobbyScreen initialRoomCode={urlRoom} onAuthenticated={handleAuthenticated} />
      </main>
    );
  }

  const me = gameState?.players.find((p) => p.id === gameState.you_id);
  const isMyTurn = Boolean(me?.is_turn && gameState?.status === "playing");
  const isHost = gameState?.players[0]?.id === gameState?.you_id;
  const winner = gameState?.players.find((p) => p.id === gameState.winner_id);
  const wonByForfeit =
    gameState?.status === "finished" &&
    gameState?.winner_id === gameState?.you_id &&
    gameState?.players?.length === 1 &&
    (me?.hand?.length ?? 1) > 0;

  return (
    <main className="app-shell">
      <header className="top-bar row">
        <div>
          <h1>Sala {session.roomCode}</h1>
          <span className={`conn-dot ${wsStatus}`}>
            {wsStatus === "connected" ? "En línea" : "Reconectando..."}
          </span>
        </div>
        <div className="row gap-sm">
          {gameState?.status === "waiting" && (
            <button type="button" className="btn small" onClick={handleCopyCode}>
              Compartir
            </button>
          )}
          <button type="button" className="btn small ghost" onClick={handleLeaveRoom}>
            Salir
          </button>
        </div>
      </header>

      {feedback && <div className="alert info">{feedback}</div>}

      {!gameState ? (
        <div className="card-panel">Cargando mesa...</div>
      ) : (
        <>
          <OpponentsBar players={gameState.players} youId={gameState.you_id} />

          {gameState.status === "waiting" && (
            <section className="card-panel stack">
              <h2>Sala de espera ({gameState.players.length} jugadores)</h2>
              <p className="hint">
                Comparte el código <strong>{session.roomCode}</strong> para que entren desde su celular.
                Mínimo 2 jugadores - Máximo 6 jugadores.
              </p>

              {isHost ? (
                <div className="stack">
                  <label className="field">
                    <span>Palabra inicial (4 letras válidas)</span>
                    <input
                      type="text"
                      maxLength={gameState.word_length}
                      value={initialWord}
                      onChange={(e) => setInitialWord(e.target.value.toUpperCase())}
                    />
                  </label>
                  <button
                    type="button"
                    className="btn primary"
                    disabled={gameState.players.length < 2}
                    onClick={() =>
                      socketRef.current?.send({
                        action: "start_game",
                        initial_word: initialWord,
                      })
                    }
                  >
                    Iniciar partida
                  </button>
                </div>
              ) : (
                <p className="hint">Esperando a que el anfitrión inicie la partida...</p>
              )}
            </section>
          )}

          {gameState.status === "playing" && (
            <>
              <GameBoard
                board={gameState.board}
                canPlay={isMyTurn}
                selectedCard={selectedCard}
                history={gameState.history}
                onSelectSlot={(position) => {
                  if (!selectedCard) return;
                  socketRef.current?.send({
                    action: "play_card",
                    card_id: selectedCard.id,
                    position,
                  });
                }}
              />

              <div className="turn-actions">
                <span className="deck-info">Mazo: {gameState.deck_count}</span>
                <button
                  type="button"
                  className="btn secondary"
                  disabled={!isMyTurn}
                  onClick={() => socketRef.current?.send({ action: "draw_or_pass" })}
                >
                  {gameState.deck_count > 0 ? "Robar carta y pasar" : "Pasar turno"}
                </button>
              </div>

              <PlayerHand
                cards={gameState.your_hand}
                selectedCardId={selectedCard?.id}
                disabled={!isMyTurn}
                onSelectCard={setSelectedCard}
              />
            </>
          )}

          {gameState.status === "finished" && (
            <section className="card-panel stack center">
              <h2>¡Partida terminada!</h2>
              <p className="winner-banner">
                Ganador: <strong>{winner?.name || "Jugador"}</strong>
              </p>
              {wonByForfeit && (
                <p className="hint">El otro jugador abandonó la partida.</p>
              )}
              <p className="hint">Palabra final: {gameState.current_word}</p>
              <button type="button" className="btn primary" onClick={handleLeaveRoom}>
                Volver al inicio
              </button>
            </section>
          )}
        </>
      )}
    </main>
  );
}