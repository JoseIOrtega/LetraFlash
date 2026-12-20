const WS_URL = import.meta.env.VITE_WS_URL || "ws://localhost:8000";

export function createRoomSocket({ roomCode, token, onMessage, onStatus }) {
  let socket = null;
  let reconnectTimer = null;
  let attempts = 0;
  let closedByUser = false;

  const connect = () => {
    if (closedByUser) return;
    onStatus?.("connecting");

    const url = `${WS_URL}/ws/${encodeURIComponent(roomCode)}?token=${encodeURIComponent(token)}`;
    socket = new WebSocket(url);

    socket.onopen = () => {
      attempts = 0;
      onStatus?.("connected");
    };

    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data);
        onMessage?.(payload);
      } catch {
        onMessage?.({ type: "error", detail: "Mensaje WS inválido." });
      }
    };

    socket.onclose = () => {
      onStatus?.("disconnected");
      if (!closedByUser) {
        const delay = Math.min(1000 * 2 ** attempts, 8000);
        attempts += 1;
        reconnectTimer = setTimeout(connect, delay);
      }
    };

    socket.onerror = () => {
      socket?.close();
    };
  };

  connect();

  return {
    send(command) {
      if (socket && socket.readyState === WebSocket.OPEN) {
        socket.send(JSON.stringify(command));
        return true;
      }
      return false;
    },
    close() {
      closedByUser = true;
      clearTimeout(reconnectTimer);
      socket?.close();
    },
  };
}