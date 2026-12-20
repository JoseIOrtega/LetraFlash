const PREFIX = "slam_session_";

export function saveSession(roomCode, session) {
  localStorage.setItem(`${PREFIX}${roomCode.toUpperCase()}`, JSON.stringify(session));
}

export function loadSession(roomCode) {
  const raw = localStorage.getItem(`${PREFIX}${roomCode.toUpperCase()}`);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function clearSession(roomCode) {
  localStorage.removeItem(`${PREFIX}${roomCode.toUpperCase()}`);
}