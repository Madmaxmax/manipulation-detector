const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const message = data?.error || "Не удалось выполнить запрос";
    throw new Error(message);
  }

  return data;
}

export function analyzeText(text) {
  return request("/api/analyze", {
    method: "POST",
    body: JSON.stringify({ text }),
  });
}

export function getHistory(limit = 20) {
  return request(`/api/history?limit=${limit}`);
}
