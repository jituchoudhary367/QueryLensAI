"use client";

import { useState, useEffect } from "react";
import { useQuery, useMutation } from "@tanstack/react-query";
import { LayoutDashboard, Play, Check, X, Loader2, ServerCrash } from "lucide-react";
import { fetchConnections, requestDashboardPlan, approveDashboardPlan } from "../../lib/api";
import { PowerBIEmbed } from "../../components/powerbi/PowerBIEmbed";
import { useSSE } from "../../lib/useSSE";

export default function VisualizationStudio() {
  const [selectedConnection, setSelectedConnection] = useState<number | null>(null);
  const [requestText, setRequestText] = useState("");
  
  // States
  const [currentPlan, setCurrentPlan] = useState<any>(null);
  const [channelId, setChannelId] = useState<string | null>(null);
  
  const sse = useSSE(channelId);
  const [generatedArtifacts, setGeneratedArtifacts] = useState<any>(null);

  useEffect(() => {
    if (sse.status === 'done' && sse.data?.embedUrl) {
      setGeneratedArtifacts({
        embedUrl: sse.data.embedUrl,
        token: sse.data.token
      });
    }
  }, [sse.status, sse.data]);

  const { data: connections = [] } = useQuery({
    queryKey: ["connections"],
    queryFn: fetchConnections,
  });

  const planMutation = useMutation({
    mutationFn: () => requestDashboardPlan(selectedConnection!, requestText),
    onSuccess: (data) => {
      setCurrentPlan(data);
    },
  });

  const approveMutation = useMutation({
    mutationFn: (chan: string) => approveDashboardPlan(currentPlan.id, chan),
    onSuccess: (data) => {
      // Background task started
    },
  });

  const handleRequestPlan = () => {
    if (!selectedConnection || !requestText.trim()) return;
    setCurrentPlan(null);
    setChannelId(null);
    setGeneratedArtifacts(null);
    planMutation.mutate();
  };

  const handleApprove = () => {
    const newChannel = `viz_${Date.now()}_${Math.random().toString(36).substring(7)}`;
    setChannelId(newChannel);
    approveMutation.mutate(newChannel);
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)] p-4 max-w-6xl mx-auto gap-6">
      <div className="flex items-center gap-3">
        <LayoutDashboard className="w-8 h-8 text-blue-600" />
        <h1 className="text-2xl font-bold">Visualization Studio (Power BI)</h1>
      </div>
      
      <div className="bg-blue-50 border border-blue-100 p-4 rounded-lg text-sm text-blue-800">
        This is the independent Visualization Engine. It translates your dashboard requests directly into Power BI Datasets, Reports, and Dashboards. It requires explicit approval of the AI plan before generation.
      </div>

      {/* Inputs */}
      <div className="bg-white p-6 border rounded-lg shadow-sm flex flex-col gap-4">
        <div className="flex gap-4">
          <div className="w-1/3">
            <label className="block text-sm font-medium mb-1">Data Source</label>
            <select
              className="w-full border p-2 rounded"
              value={selectedConnection || ""}
              onChange={(e) => setSelectedConnection(Number(e.target.value))}
            >
              <option value="" disabled>Select connection</option>
              {connections.map((conn: any) => (
                <option key={conn.id} value={conn.id}>{conn.name}</option>
              ))}
            </select>
          </div>
          <div className="flex-1">
            <label className="block text-sm font-medium mb-1">Dashboard Request</label>
            <div className="flex gap-2">
              <input
                type="text"
                className="flex-1 border p-2 rounded focus:ring-2 focus:ring-blue-500"
                placeholder="e.g. Build a sales dashboard showing revenue by region and top products"
                value={requestText}
                onChange={(e) => setRequestText(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && handleRequestPlan()}
              />
              <button
                onClick={handleRequestPlan}
                disabled={!selectedConnection || !requestText.trim() || planMutation.isPending}
                className="bg-blue-600 text-white px-4 py-2 rounded flex items-center gap-2 hover:bg-blue-700 disabled:opacity-50"
              >
                {planMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
                Plan Dashboard
              </button>
            </div>
          </div>
        </div>
        {planMutation.isError && (
          <div className="text-red-600 text-sm">{planMutation.error.message}</div>
        )}
      </div>

      {/* Plan Preview */}
      {currentPlan && !generationStatus && (
        <div className="bg-white border-2 border-purple-200 rounded-lg shadow-sm overflow-hidden flex flex-col flex-1">
          <div className="bg-purple-50 px-6 py-4 border-b border-purple-100 flex justify-between items-center">
            <h2 className="font-semibold text-purple-900">Dashboard Plan Review</h2>
            <div className="flex gap-2">
              <button 
                className="px-4 py-2 bg-white border rounded text-gray-700 hover:bg-gray-50 flex items-center gap-2 text-sm"
                onClick={() => setCurrentPlan(null)}
              >
                <X className="w-4 h-4" /> Cancel
              </button>
              <button 
                className="px-4 py-2 bg-purple-600 text-white rounded hover:bg-purple-700 flex items-center gap-2 text-sm disabled:opacity-50"
                onClick={handleApprove}
                disabled={approveMutation.isPending || sse.status !== 'idle'}
              >
                {approveMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Check className="w-4 h-4" />}
                Approve & Generate Dashboard
              </button>
            </div>
          </div>
          <div className="p-6 overflow-auto flex-1">
            <h3 className="text-xl font-bold mb-4">{currentPlan.spec_json.dashboard_title}</h3>
            
            <div className="mb-6">
              <h4 className="font-semibold mb-2">KPIs</h4>
              <div className="flex gap-2 flex-wrap">
                {currentPlan.spec_json.kpis.map((kpi: string, i: number) => (
                  <span key={i} className="bg-gray-100 px-3 py-1 rounded-full text-sm">{kpi}</span>
                ))}
              </div>
            </div>

            <div>
              <h4 className="font-semibold mb-2">Proposed Visuals</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {currentPlan.spec_json.visuals.map((v: any, i: number) => (
                  <div key={i} className="border p-4 rounded bg-gray-50 flex flex-col gap-1">
                    <span className="font-medium text-gray-800">{v.title}</span>
                    <span className="text-xs text-gray-500 uppercase">{v.type.replace('_', ' ')}</span>
                    <div className="text-sm mt-2">
                      <p><strong>Metric:</strong> {v.metric}</p>
                      {v.dimension && <p><strong>Dimension:</strong> {v.dimension}</p>}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Generation Status & Result */}
      {sse.status !== 'idle' && (
        <div className="bg-white border rounded-lg shadow-sm p-6 flex flex-col items-center flex-1">
          {generatedArtifacts ? (
            <div className="w-full h-full flex flex-col gap-4">
              <div className="text-green-600 font-semibold flex items-center gap-2 justify-center mb-4">
                <Check className="w-5 h-5" /> Dashboard successfully deployed
              </div>
              <PowerBIEmbed embedUrl={generatedArtifacts.embedUrl} token={generatedArtifacts.token} />
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-full text-gray-500 gap-4">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-purple-500"></div>
              <div className="text-lg font-medium text-purple-600 uppercase tracking-wide">
                {sse.status === 'connecting' ? 'Connecting...' : sse.status}
              </div>
              {sse.data?.message && (
                <div className="text-sm text-gray-500 max-w-md text-center">
                  {sse.data.message}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
