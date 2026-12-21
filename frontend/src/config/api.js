const RAW_API_URL = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
const RAW_WS_URL = (import.meta.env.VITE_WS_URL || "").trim().replace(/\/+$/, "");

function inferHttpBase() {
  if (RAW_API_URL) return RAW_API_URL;
  if (typeof window !== "undefined" && window.location?.origin) {
    return window.location.origin;
  }
  return "";
}

function toWsBase(httpBase) {
  if (RAW_WS_URL) return RAW_WS_URL;
  if (!httpBase) return "";
  if (httpBase.startsWith("https://")) return "wss://" + httpBase.slice("https://".length);
  if (httpBase.startsWith("http://")) return "ws://" + httpBase.slice("http://".length);
  return httpBase;
}

export const API_BASE_URL = inferHttpBase();
export const WS_BASE_URL = toWsBase(API_BASE_URL);

export function buildApiUrl(path) {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE_URL}${cleanPath}`;
}

export function buildRoomWsUrl(roomCode, token) {
  const code = encodeURIComponent(String(roomCode || "").toUpperCase());
  const params = new URLSearchParams({ token });
  return `${WS_BASE_URL}/ws/${code}?${params.toString()}`;
}