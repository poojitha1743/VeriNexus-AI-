import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const API = axios.create({
  baseURL: BASE_URL,
  timeout: 60000,
});

API.interceptors.request.use((config) => {
  const token = localStorage.getItem("verinexus_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export async function streamTravelPlan(preferences, onEvent) {
  const token = localStorage.getItem("verinexus_token");
  const headers = { "Content-Type": "application/json" };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${BASE_URL}/api/travel/plan/stream`, {
    method: "POST",
    headers,
    body: JSON.stringify(preferences),
  });

  if (!response.ok || !response.body) {
    let msg = `Request failed (${response.status})`;
    try {
      const err = await response.json();
      msg = err.detail || msg;
    } catch {
      // ignore parse failure
    }
    throw new Error(msg);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";
  let finalPlan = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const lines = buffer.split("\n\n");
    buffer = lines.pop() || "";

    for (const chunk of lines) {
      const dataLine = chunk
        .split("\n")
        .find((l) => l.startsWith("data: "));
      if (!dataLine) continue;
      const evt = JSON.parse(dataLine.slice(6));
      if (evt.type === "error") {
        throw new Error(evt.detail || "Multi-agent orchestration failed.");
      }
      if (evt.type === "complete") {
        finalPlan = evt.plan;
      }
      onEvent(evt);
    }
  }
  return finalPlan;
}

export default API;
