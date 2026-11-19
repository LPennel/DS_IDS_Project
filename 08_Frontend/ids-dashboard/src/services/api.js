// Backend API client. The dashboard talks ONLY to the Backend (port 8000),
// never to the DB Manager (8001) or MySQL (locked design rule).

export const API_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const TOKEN_KEY = "ids_token";

export function getToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  sessionStorage.removeItem(TOKEN_KEY);
}

// Error with the HTTP status, so the UI can react to 401 vs 503.
export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  if (auth && getToken()) headers["Authorization"] = `Bearer ${getToken()}`;

  let response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, "No response from the Backend (not running on port 8000, or it hit an internal error - check Tab E)");
  }

  let data = null;
  try {
    data = await response.json();
  } catch {
    data = null;
  }

  if (!response.ok) {
    throw new ApiError(response.status, data?.detail || `HTTP ${response.status}`);
  }
  return data;
}

export const api = {
  login: (username, password) =>
    request("/auth/login", { method: "POST", body: { username, password }, auth: false }),
  me: () => request("/auth/me"),
  simulate: () => request("/simulate", { method: "POST" }),
  networkEvents: () => request("/network_events"),
  detections: () => request("/detections"),
  alerts: () => request("/alerts"),
  breakerStatus: () => request("/circuit-breaker/status", { auth: false }),
};
