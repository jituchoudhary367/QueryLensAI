"use client";

import { useEffect, useState } from "react";
import { fetchConnections, deleteConnection, testConnection } from "@/lib/api";

export default function DataSourcesPage() {
  const [connections, setConnections] = useState<any[]>([]);

  const loadConnections = async () => {
    try {
      const data = await fetchConnections();
      setConnections(data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    loadConnections();
  }, []);

  const handleTest = async (id: number) => {
    try {
      await testConnection(id);
      alert("Connection is healthy!");
    } catch (err) {
      alert("Connection test failed!");
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await deleteConnection(id);
      loadConnections();
    } catch (err) {
      alert("Failed to delete connection.");
    }
  };

  return (
    <div className="p-8 max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Data Sources</h1>
        <button className="bg-blue-600 text-white px-4 py-2 rounded">
          Add Connection
        </button>
      </div>

      <div className="border rounded-lg p-4">
        {connections.length === 0 ? (
          <p className="text-gray-500">No connections added yet.</p>
        ) : (
          <table className="w-full text-left">
            <thead>
              <tr className="border-b">
                <th className="py-2">Name</th>
                <th className="py-2">Engine</th>
                <th className="py-2">Host</th>
                <th className="py-2">Database</th>
                <th className="py-2">Schema Status</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {connections.map((conn) => (
                <tr key={conn.id} className="border-b">
                  <td className="py-2">{conn.name}</td>
                  <td className="py-2">{conn.engine}</td>
                  <td className="py-2">{conn.host || "Local"}</td>
                  <td className="py-2">{conn.database}</td>
                  <td className="py-2">
                    {conn.schema_status === 'stale' ? (
                      <span className="text-xs bg-red-100 text-red-700 px-2 py-1 rounded">Stale</span>
                    ) : (
                      <span className="text-xs bg-green-100 text-green-700 px-2 py-1 rounded">Active</span>
                    )}
                  </td>
                  <td className="py-2 space-x-2">
                    <button
                      onClick={() => handleTest(conn.id)}
                      className="text-sm text-green-600"
                    >
                      Test
                    </button>
                    <button
                      onClick={() => handleDelete(conn.id)}
                      className="text-sm text-red-600"
                    >
                      Delete
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
