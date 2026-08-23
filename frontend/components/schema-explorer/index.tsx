"use client";

import { useState } from "react";
import { ChevronRight, ChevronDown, Database, Table, Columns } from "lucide-react";

export function SchemaExplorer({ schema }: { schema: any[] }) {
  const [expandedTables, setExpandedTables] = useState<Record<string, boolean>>({});

  const toggleTable = (tableName: string) => {
    setExpandedTables((prev) => ({
      ...prev,
      [tableName]: !prev[tableName],
    }));
  };

  if (!schema || schema.length === 0) {
    return <div className="text-gray-500 p-4 border rounded">No schema extracted yet.</div>;
  }

  return (
    <div className="border rounded-lg p-4 bg-gray-50 max-h-[600px] overflow-y-auto">
      <h3 className="font-semibold text-lg flex items-center mb-4">
        <Database className="w-5 h-5 mr-2" /> Database Schema
      </h3>
      <div className="space-y-2">
        {schema.map((table) => (
          <div key={table.table_name} className="border bg-white rounded p-2">
            <div
              className="flex items-center cursor-pointer hover:bg-gray-50"
              onClick={() => toggleTable(table.table_name)}
            >
              {expandedTables[table.table_name] ? (
                <ChevronDown className="w-4 h-4 mr-2" />
              ) : (
                <ChevronRight className="w-4 h-4 mr-2" />
              )}
              <Table className="w-4 h-4 mr-2 text-blue-600" />
              <span className="font-medium">{table.table_name}</span>
            </div>
            
            {expandedTables[table.table_name] && (
              <div className="mt-2 ml-6 pl-2 border-l border-gray-200">
                {table.columns.map((col: any) => (
                  <div key={col.name} className="flex items-center py-1 text-sm text-gray-700">
                    <Columns className="w-3 h-3 mr-2 text-gray-400" />
                    <span className="w-32 truncate" title={col.name}>{col.name}</span>
                    <span className="text-gray-400 text-xs font-mono ml-4">{col.type}</span>
                    {col.primary_key && (
                      <span className="ml-2 text-xs bg-yellow-100 text-yellow-800 px-1 rounded">PK</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
