const API_BASE = "http://localhost:8000/api/v1";

export async function fetchConnections() {
  const res = await fetch(`${API_BASE}/connections/`);
  if (!res.ok) throw new Error("Failed to fetch connections");
  return res.json();
}

export async function createConnection(data: any) {
  const res = await fetch(`${API_BASE}/connections/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error("Failed to create connection");
  return res.json();
}

export async function testConnection(id: number) {
  const res = await fetch(`${API_BASE}/connections/${id}/test`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Connection test failed");
  return res.json();
}

export async function deleteConnection(id: number) {
  const res = await fetch(`${API_BASE}/connections/${id}`, {
    method: "DELETE",
  });
  if (!res.ok) throw new Error("Failed to delete connection");
  return true;
}
