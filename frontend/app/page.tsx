"use client";

import { useQuery } from "@tanstack/react-query";
import { fetchConnections } from "../lib/api";
import Link from "next/link";
import { Database, LayoutDashboard, TerminalSquare, LineChart, Shield, Activity, Plus } from "lucide-react";

export default function Home() {
  const { data: connections = [], isLoading } = useQuery({
    queryKey: ["connections"],
    queryFn: fetchConnections,
  });

  if (isLoading) return <div className="p-8">Loading...</div>;

  return (
    <div className="p-8 max-w-6xl mx-auto flex flex-col gap-8">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold">QueryLens AI Data Platform</h1>
        <p className="text-gray-500">Welcome to your intelligent data workspace.</p>
      </div>

      {connections.length === 0 ? (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-12 flex flex-col items-center justify-center text-center gap-4">
          <Database className="w-12 h-12 text-blue-400" />
          <h2 className="text-xl font-semibold text-blue-900">Connect a database to get started</h2>
          <p className="text-blue-700 max-w-md">
            QueryLens requires at least one database connection to begin querying, analyzing, and visualizing your data.
          </p>
          <Link href="/connections" className="bg-blue-600 text-white px-6 py-2 rounded-lg font-medium hover:bg-blue-700 transition mt-2">
            Add Connection
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="border rounded-lg p-4 bg-white shadow-sm flex flex-col gap-2">
              <div className="flex items-center gap-2 text-gray-500 mb-2">
                <Database className="w-5 h-5 text-blue-500" />
                <span className="font-semibold">Connections</span>
              </div>
              <div className="text-3xl font-bold">{connections.length}</div>
              <div className="text-sm text-green-600 flex items-center gap-1">
                <Activity className="w-4 h-4" /> All Systems Healthy
              </div>
            </div>
            
            <Link href="/query-studio" className="border rounded-lg p-4 bg-white shadow-sm hover:border-blue-300 hover:shadow-md transition flex flex-col gap-2 group cursor-pointer">
              <div className="flex items-center gap-2 text-gray-500 mb-2">
                <TerminalSquare className="w-5 h-5 text-purple-500" />
                <span className="font-semibold group-hover:text-purple-600 transition">Query Studio</span>
              </div>
              <p className="text-sm text-gray-600">Ask questions in natural language and get SQL results.</p>
            </Link>

            <div className="border rounded-lg p-4 bg-white shadow-sm flex flex-col gap-2 opacity-75">
              <div className="flex items-center gap-2 text-gray-500 mb-2">
                <LineChart className="w-5 h-5 text-orange-500" />
                <span className="font-semibold">AI Insights</span>
              </div>
              <p className="text-sm text-gray-600">Automated profiling, anomaly detection, and reports.</p>
            </div>

            <Link href="/visualization-studio" className="border rounded-lg p-4 bg-white shadow-sm hover:border-blue-300 hover:shadow-md transition flex flex-col gap-2 group cursor-pointer">
              <div className="flex items-center gap-2 text-gray-500 mb-2">
                <LayoutDashboard className="w-5 h-5 text-green-500" />
                <span className="font-semibold group-hover:text-green-600 transition">Dashboards</span>
              </div>
              <p className="text-sm text-gray-600">Generate Power BI dashboards from text prompts.</p>
            </Link>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-8 mt-4">
            <div className="flex flex-col gap-4">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                Recent Queries
              </h2>
              <div className="border rounded-lg bg-white overflow-hidden">
                <div className="p-8 text-center text-gray-500 text-sm">
                  No recent queries found. Head to <Link href="/query-studio" className="text-blue-600 hover:underline">Query Studio</Link> to start.
                </div>
              </div>
            </div>
            
            <div className="flex flex-col gap-4">
              <h2 className="text-xl font-semibold flex items-center gap-2">
                Recent Dashboards
              </h2>
              <div className="border rounded-lg bg-white overflow-hidden">
                <div className="p-8 text-center text-gray-500 text-sm">
                  No dashboards generated yet. Try the <Link href="/visualization-studio" className="text-blue-600 hover:underline">Visualization Studio</Link>.
                </div>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
