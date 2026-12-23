const API_BASE = "/api/v1";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      "x-actor-id": "soc-analyst-ui",
      "x-actor-role": "admin",
      ...(options.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  listBanks: () => request("/banks"),
  createBank: (data) => request("/banks", { method: "POST", body: JSON.stringify(data) }),
  listDomains: (q = "") => request(`/domains${q ? `?q=${encodeURIComponent(q)}` : ""}`),
  getDomain: (id) => request(`/domains/${id}`),
  getEvidence: (id) => request(`/domains/${id}/evidence`),
  getTimeline: (id) => request(`/domains/${id}/timeline`),
  getRelationships: (id) => request(`/domains/${id}/relationships`),
  triggerDiscovery: (data) => request("/discovery/jobs", { method: "POST", body: JSON.stringify(data) }),
  listAlerts: () => request("/alerts"),
  updateAlert: (id, status) => request(`/alerts/${id}`, { method: "PATCH", body: JSON.stringify({ status }) }),
  submitDisposition: (id, disposition, note) =>
    request(`/alerts/${id}/disposition`, { method: "POST", body: JSON.stringify({ disposition, note }) }),
};
