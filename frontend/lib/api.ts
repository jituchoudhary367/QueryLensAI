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

export async function fetchSchema(connectionId: number) {
  const res = await fetch(`${API_BASE}/schema/${connectionId}`);
  if (!res.ok) throw new Error("Failed to fetch schema");
  return res.json();
}

export async function syncSchema(connectionId: number) {
  const res = await fetch(`${API_BASE}/schema/${connectionId}/sync`, {
    method: "POST",
  });
  if (!res.ok) throw new Error("Failed to sync schema");
  return res.json();
}

export async function executeQuery(connectionId: number, question: string, previousQuestion?: string, previousSql?: string) {
  const res = await fetch(`${API_BASE}/query/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ connection_id: connectionId, question, previous_question: previousQuestion, previous_sql: previousSql }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function executeManualQuery(connectionId: number, sql: string) {
  const res = await fetch(`${API_BASE}/query/editor/execute`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ connection_id: connectionId, sql }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function generateAnalysis(question: string, sql: string, rows: any[], columns: string[]) {
  const res = await fetch(`${API_BASE}/analysis/generate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, sql, rows, columns }),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function requestDashboardPlan(connectionId: number, request: string) {
  const res = await fetch(`${API_BASE}/visualization/plan`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ connection_id: connectionId, request }),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(err.detail || "Request failed");
  }
  return res.json();
}

export async function approveDashboardPlan(planId: number) {
  const res = await fetch(`${API_BASE}/visualization/plans/${planId}/approve`, {
    method: "POST",
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export async function fetchPermissions(connectionId: number) {
  const res = await fetch(`${API_BASE}/permissions/${connectionId}`);
  if (!res.ok) throw new Error("Failed to fetch permissions");
  return res.json();
}

export async function updatePermissions(connectionId: number, updates: any[]) {
  const res = await fetch(`${API_BASE}/permissions/batch`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ connection_id: connectionId, updates }),
  });
  if (!res.ok) throw new Error("Failed to update permissions");
  return res.json();
}
