import React from 'react';

export function PowerBIEmbed({ embedUrl, token }: { embedUrl: string, token: string }) {
  if (!embedUrl) return null;

  return (
    <div className="w-full h-[600px] border rounded bg-gray-50 flex items-center justify-center flex-col gap-4">
      {/* 
        Real implementation would use powerbi-client-react library
        <PowerBIEmbed
          embedConfig={{
            type: 'report',
            id: '<report-id>',
            embedUrl: embedUrl,
            accessToken: token,
            settings: { ... }
          }}
        />
      */}
      <div className="bg-yellow-100 text-yellow-800 px-4 py-2 rounded font-semibold text-sm">
        [Simulated Power BI Iframe]
      </div>
      <p className="text-gray-500 text-sm">URL: {embedUrl}</p>
      <p className="text-gray-500 text-xs">Token: {token.substring(0, 20)}...</p>
    </div>
  );
}
