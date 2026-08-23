"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Play, Database, Table as TableIcon } from "lucide-react";
import { fetchConnections, fetchSchema, executeQuery } from "../../lib/api";
import { SchemaExplorer } from "../../components/schema-explorer";

export default function QueryStudio() {
  const [selectedConnection, setSelectedConnection] = useState<number | null>(null);
  const [question, setQuestion] = useState("");
  const [activeTab, setActiveTab] = useState<"results" | "sql">("results");

  const { data: connections = [], isLoading: loadingConnections } = useQuery({
    queryKey: ["connections"],
    queryFn: fetchConnections,
  });

  const { data: schemaData } = useQuery({
    queryKey: ["schema", selectedConnection],
    queryFn: () => fetchSchema(selectedConnection!),
    enabled: !!selectedConnection,
  });

  const queryMutation = useMutation({
    mutationFn: () => executeQuery(selectedConnection!, question),
  });

  const handleRunQuery = () => {
    if (!selectedConnection) return;
    if (!question.trim()) return;
    queryMutation.mutate();
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] p-4 gap-4">
      {/* Left Sidebar: Data Sources & Schema */}
      <div className="w-1/4 flex flex-col gap-4 border-r pr-4">
        <div>
          <label className="block text-sm font-medium mb-2">Data Source</label>
          <select
            className="w-full border p-2 rounded"
            value={selectedConnection || ""}
            onChange={(e) => setSelectedConnection(Number(e.target.value))}
          >
            <option value="" disabled>Select a connection</option>
            {connections.map((conn: any) => (
              <option key={conn.id} value={conn.id}>{conn.name} ({conn.engine})</option>
            ))}
          </select>
        </div>

        {selectedConnection && (
          <div className="flex-1 overflow-hidden flex flex-col">
            <h3 className="text-sm font-medium mb-2 flex items-center">
              <Database className="w-4 h-4 mr-2" /> Schema
            </h3>
            <div className="flex-1 overflow-y-auto">
              {schemaData && schemaData.tables ? (
                <SchemaExplorer schema={schemaData.tables} />
              ) : (
                <div className="text-sm text-gray-500">Loading schema...</div>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Main Content: Natural Language Input & Results */}
      <div className="flex-1 flex flex-col gap-4">
        {/* Input Area */}
        <div className="bg-white p-4 border rounded-lg shadow-sm">
          <label className="block text-sm font-medium mb-2 text-gray-700">Ask a question</label>
          <div className="flex gap-2">
            <input
              type="text"
              className="flex-1 border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder="e.g. Show me the top 10 customers by revenue"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleRunQuery()}
            />
            <button
              onClick={handleRunQuery}
              disabled={!selectedConnection || !question.trim() || queryMutation.isPending}
              className="bg-blue-600 text-white px-4 py-2 rounded flex items-center gap-2 hover:bg-blue-700 disabled:opacity-50"
            >
              <Play className="w-4 h-4" />
              {queryMutation.isPending ? "Running..." : "Run"}
            </button>
          </div>
        </div>

        {/* Results Area */}
        <div className="flex-1 border rounded-lg shadow-sm bg-white flex flex-col overflow-hidden">
          <div className="border-b px-4 py-2 flex gap-4 bg-gray-50">
            <button
              className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "results" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
              onClick={() => setActiveTab("results")}
            >
              Results
            </button>
            <button
              className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "sql" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
              onClick={() => setActiveTab("sql")}
            >
              Generated SQL
            </button>
          </div>
          
          <div className="flex-1 overflow-auto p-4">
            {queryMutation.isError && (
              <div className="text-red-600 bg-red-50 p-4 rounded border border-red-100">
                <p className="font-semibold mb-1">Error</p>
                {queryMutation.error.message}
              </div>
            )}
            
            {!queryMutation.data && !queryMutation.isError && !queryMutation.isPending && (
              <div className="h-full flex items-center justify-center text-gray-400">
                Ask a question to see results
              </div>
            )}

            {queryMutation.data && activeTab === "sql" && (
              <div className="bg-gray-900 text-green-400 p-4 rounded overflow-auto font-mono text-sm whitespace-pre-wrap">
                {queryMutation.data.sql}
              </div>
            )}

            {queryMutation.data && activeTab === "results" && (
              <div className="overflow-x-auto">
                <div className="mb-2 text-sm text-gray-500 flex justify-between">
                  <span>{queryMutation.data.row_count} rows returned</span>
                  <span>Execution time: {queryMutation.data.execution_time_ms.toFixed(2)} ms</span>
                </div>
                {queryMutation.data.rows.length === 0 ? (
                  <div className="text-gray-500 py-4">No results found.</div>
                ) : (
                  <table className="min-w-full divide-y divide-gray-200 text-sm">
                    <thead className="bg-gray-50">
                      <tr>
                        {queryMutation.data.columns.map((col: string) => (
                          <th key={col} className="px-4 py-3 text-left font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap">
                            {col}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {queryMutation.data.rows.map((row: any, i: number) => (
                        <tr key={i} className="hover:bg-gray-50">
                          {queryMutation.data.columns.map((col: string) => (
                            <td key={`${i}-${col}`} className="px-4 py-2 whitespace-nowrap text-gray-900">
                              {row[col] !== null ? String(row[col]) : <span className="text-gray-400 italic">null</span>}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
