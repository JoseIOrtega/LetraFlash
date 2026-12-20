const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || `Error HTTP ${response.status}`);
  }
  return data;
}

export async function createRoom(hostName, wordLength = 4) {
  const res = await fetch(`${API_URL}/rooms`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ host_name: hostName, word_length: wordLength }),
  });
  return parseResponse(res);
}

export async function joinRoom(roomCode, playerName) {
  const normalizedCode = roomCode.trim().toUpperCase();
  const res = await fetch(`${API_URL}/rooms/${normalizedCode}/join`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ player_name: playerName }),
  });
  return parseResponse(res);
}