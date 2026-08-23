"use client";

import { useState, useEffect, useRef } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { Play, Database, Sparkles, Save, ArrowRight, ServerCrash } from "lucide-react";
import { fetchConnections, fetchSchema, executeQuery, executeManualQuery, generateAnalysis } from "../../lib/api";
import { SchemaExplorer } from "../../components/schema-explorer";
import { QuickChart } from "../../components/quick-charts/QuickChart";
import { InsightsPanel } from "../../components/analysis/InsightsPanel";
import { useSSE } from "../../lib/useSSE";

export default function QueryStudio() {
  const [selectedConnection, setSelectedConnection] = useState<number | null>(null);
  
  // Query state
  const [question, setQuestion] = useState("");
  const [sqlContext, setSqlContext] = useState({ question: "", sql: "" });
  const [isFollowUp, setIsFollowUp] = useState(false);
  const [channelId, setChannelId] = useState<string | null>(null);
  
  // Editor state
  const [editableSql, setEditableSql] = useState("");
  
  // Tab state
  const [activeTab, setActiveTab] = useState<"results" | "sql" | "visualize" | "insights">("results");
  
  // Query Result State
  const [queryResult, setQueryResult] = useState<any>(null);
  const [queryError, setQueryError] = useState<string | null>(null);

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
    mutationFn: () => {
      if (isFollowUp) {
        return executeQuery(selectedConnection!, question, sqlContext.question, sqlContext.sql);
      }
      return executeQuery(selectedConnection!, question);
    },
    onSuccess: (data) => {
      setQueryResult(data);
      setEditableSql(data.sql);
      setSqlContext({ question, sql: data.sql });
      setQueryError(null);
      setIsFollowUp(false);
      setQuestion(""); // clear input for next question
      setActiveTab("results");
    },
    onError: (error: any) => {
      setQueryError(error.message || "Execution failed");
    }
  });

  const manualQueryMutation = useMutation({
    mutationFn: () => executeManualQuery(selectedConnection!, editableSql),
    onSuccess: (data) => {
      setQueryResult(data);
      setQueryError(null);
      setActiveTab("results");
      // Update context sql
      setSqlContext(prev => ({ ...prev, sql: data.sql }));
    },
    onError: (error: any) => {
      setQueryError(error.message || "Manual execution failed");
    }
  });

  const analysisMutation = useMutation({
    mutationFn: () => generateAnalysis(sqlContext.question, sqlContext.sql, queryResult.rows, queryResult.columns),
  });

  const handleRunQuery = () => {
    if (!selectedConnection) return;
    if (!question.trim()) return;
    queryMutation.mutate();
  };

  const handleRunManualSql = () => {
    if (!selectedConnection) return;
    if (!editableSql.trim()) return;
    manualQueryMutation.mutate();
  };
  
  const handleGenerateAnalysis = () => {
    if (!queryResult) return;
    analysisMutation.mutate();
    setActiveTab("insights");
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
            onChange={(e) => {
              setSelectedConnection(Number(e.target.value));
              setQueryResult(null);
              setSqlContext({ question: "", sql: "" });
            }}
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
        
        {/* Context Breadcrumb */}
        {sqlContext.question && (
          <div className="bg-blue-50 text-blue-800 px-4 py-2 rounded text-sm flex items-center justify-between">
            <div>
              <span className="font-semibold">Context: </span> {sqlContext.question}
            </div>
            <button 
              className="text-blue-600 hover:underline text-xs"
              onClick={() => {
                setSqlContext({question: "", sql: ""});
                setIsFollowUp(false);
                setQueryResult(null);
                setEditableSql("");
              }}
            >
              Clear Context
            </button>
          </div>
        )}

        {/* Input Area */}
        <div className="bg-white p-4 border rounded-lg shadow-sm">
          <label className="block text-sm font-medium mb-2 text-gray-700">
            {sqlContext.question ? "Ask a follow-up question" : "Ask a question"}
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              className="flex-1 border p-2 rounded focus:ring-2 focus:ring-blue-500 outline-none"
              placeholder={sqlContext.question ? "e.g. Break that down by region" : "e.g. Show me the top 10 customers"}
              value={question}
              onChange={(e) => {
                setQuestion(e.target.value);
                if (sqlContext.question) setIsFollowUp(true);
              }}
              onKeyDown={(e) => e.key === "Enter" && handleRunQuery()}
            />
            <button
              onClick={handleRunQuery}
              disabled={!selectedConnection || !question.trim() || queryMutation.isPending}
              className="bg-blue-600 text-white px-4 py-2 rounded flex items-center gap-2 hover:bg-blue-700 disabled:opacity-50"
            >
              <Play className="w-4 h-4" />
              {queryMutation.isPending ? "Generating..." : "Generate"}
            </button>
          </div>
        </div>

        {/* Results Area */}
        <div className="flex-1 border rounded-lg shadow-sm bg-white flex flex-col overflow-hidden">
          <div className="border-b px-4 py-2 flex gap-4 bg-gray-50 items-center justify-between">
            <div className="flex gap-4">
              <button
                className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "results" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
                onClick={() => setActiveTab("results")}
              >
                Data
              </button>
              <button
                className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "sql" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
                onClick={() => setActiveTab("sql")}
              >
                SQL Editor
              </button>
              <button
                className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "visualize" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
                onClick={() => setActiveTab("visualize")}
                disabled={!queryResult}
              >
                Visualize
              </button>
              <button
                className={`px-3 py-1 text-sm font-medium rounded ${activeTab === "insights" ? "bg-white shadow-sm" : "text-gray-500 hover:text-gray-700"}`}
                onClick={() => setActiveTab("insights")}
                disabled={!queryResult}
              >
                Insights
              </button>
            </div>
            
            {queryResult && (
              <div className="flex gap-2">
                <button 
                  className="text-xs bg-purple-100 text-purple-700 px-2 py-1 rounded flex items-center gap-1 hover:bg-purple-200"
                  onClick={handleGenerateAnalysis}
                  disabled={analysisMutation.isPending}
                >
                  <Sparkles className="w-3 h-3" />
                  {analysisMutation.isPending ? "Analyzing..." : "AI Analysis"}
                </button>
                <button className="text-xs bg-gray-100 text-gray-700 px-2 py-1 rounded flex items-center gap-1 hover:bg-gray-200">
                  <Save className="w-3 h-3" /> Save Query
                </button>
              </div>
            )}
          </div>
          
          <div className="flex-1 overflow-auto p-4">
            {queryError && (
              <div className="text-red-600 bg-red-50 p-4 rounded border border-red-100 mb-4">
                <p className="font-semibold mb-1">Error</p>
                {queryError}
              </div>
            )}
            
            {!queryResult && !queryError && !queryMutation.isPending && sse.status === 'idle' && (
              <div className="h-full flex items-center justify-center text-gray-400">
                Ask a question to begin
              </div>
            )}
            
            {(queryMutation.isPending || sse.status !== 'idle') && !queryResult && !queryError && (
              <div className="h-full flex flex-col items-center justify-center text-gray-500 gap-4">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
                <div className="text-lg font-medium text-blue-600 uppercase tracking-wide">
                  {sse.status === 'connecting' ? 'Connecting...' : sse.status}
                </div>
                {sse.data?.message && (
                  <div className="text-sm text-gray-500 max-w-md text-center">
                    {sse.data.message}
                  </div>
                )}
                {sse.data?.sql && (
                  <pre className="text-xs bg-gray-100 p-2 rounded mt-2 max-w-md overflow-x-auto">
                    {sse.data.sql}
                  </pre>
                )}
              </div>
            )}

            {/* SQL Editor Tab */}
            {activeTab === "sql" && (
              <div className="flex flex-col h-full gap-2">
                <div className="text-xs text-gray-500">Edit the SQL below. Note: Execution will still pass through the safety policy engine (Read-Only).</div>
                <textarea 
                  className="flex-1 bg-gray-900 text-green-400 p-4 rounded font-mono text-sm outline-none resize-none"
                  value={editableSql}
                  onChange={(e) => setEditableSql(e.target.value)}
                />
                <div className="flex justify-end">
                  <button 
                    onClick={handleRunManualSql}
                    disabled={manualQueryMutation.isPending}
                    className="bg-gray-800 text-white px-4 py-2 rounded text-sm hover:bg-gray-700 flex items-center gap-2"
                  >
                    <Play className="w-4 h-4" />
                    {manualQueryMutation.isPending ? "Running..." : "Run SQL"}
                  </button>
                </div>
              </div>
            )}

            {/* Results Tab */}
            {queryResult && activeTab === "results" && (
              <div className="overflow-x-auto">
                <div className="mb-2 text-sm text-gray-500 flex justify-between">
                  <span>{queryResult.row_count} rows returned</span>
                  <span>Execution time: {queryResult.execution_time_ms?.toFixed(2) || 0} ms</span>
                </div>
                {queryResult.rows.length === 0 ? (
                  <div className="text-gray-500 py-4">No results found.</div>
                ) : (
                  <table className="min-w-full divide-y divide-gray-200 text-sm">
                    <thead className="bg-gray-50">
                      <tr>
                        {queryResult.columns.map((col: string) => (
                          <th key={col} className="px-4 py-3 text-left font-medium text-gray-500 uppercase tracking-wider whitespace-nowrap">
                            {col}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {queryResult.rows.map((row: any, i: number) => (
                        <tr key={i} className="hover:bg-gray-50">
                          {queryResult.columns.map((col: string) => (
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

            {/* Visualize Tab */}
            {queryResult && activeTab === "visualize" && (
               <QuickChart data={queryResult.rows} columns={queryResult.columns} />
            )}

            {/* Insights Tab */}
            {queryResult && activeTab === "insights" && (
               <>
                 {analysisMutation.isPending ? (
                   <div className="flex items-center justify-center h-full text-gray-500 flex-col gap-2">
                     <Sparkles className="w-8 h-8 animate-pulse text-purple-500" />
                     <span>Analyzing data profile...</span>
                   </div>
                 ) : analysisMutation.data ? (
                   <InsightsPanel insights={analysisMutation.data} />
                 ) : (
                   <div className="text-center text-gray-500 mt-10">
                     Click "AI Analysis" to generate an executive summary, trends, and anomalies.
                   </div>
                 )}
               </>
            )}

          </div>
        </div>
      </div>
    </div>
  );
}
