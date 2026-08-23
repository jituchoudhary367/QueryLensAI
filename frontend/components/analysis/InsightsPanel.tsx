import React from 'react';

export function InsightsPanel({ insights }: { insights: any }) {
  if (!insights) return null;

  return (
    <div className="flex flex-col gap-4 mt-6 border-t pt-4">
      <h3 className="text-xl font-bold">Key Insights</h3>
      <p className="text-gray-700">{insights.summary}</p>
      
      {insights.metrics && insights.metrics.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {insights.metrics.map((m: any, i: number) => (
            <div key={i} className="p-4 border rounded bg-gray-50 flex flex-col items-center">
              <span className="text-sm text-gray-500 uppercase">{m.name}</span>
              <span className="text-2xl font-bold">{m.value}</span>
              {m.trend && (
                <span className={`text-sm ${m.trend === 'up' ? 'text-green-600' : m.trend === 'down' ? 'text-red-600' : 'text-gray-500'}`}>
                  {m.trend === 'up' ? '↑' : m.trend === 'down' ? '↓' : '→'} {m.trend_percentage}
                </span>
              )}
            </div>
          ))}
        </div>
      )}

      {insights.observations && insights.observations.length > 0 && (
        <div className="mt-4">
          <h4 className="font-semibold text-gray-800 mb-2">Observations</h4>
          <ul className="list-disc pl-5 space-y-1 text-gray-700">
            {insights.observations.map((obs: string, i: number) => (
              <li key={i}>{obs}</li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
