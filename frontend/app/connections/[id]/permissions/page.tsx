"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useParams, useRouter } from "next/navigation";
import { fetchSchema, fetchPermissions, updatePermissions } from "../../../../lib/api";
import { Shield, Save, ArrowLeft, Loader2 } from "lucide-react";

export default function PermissionsPage() {
  const params = useParams();
  const router = useRouter();
  const queryClient = useQueryClient();
  const connectionId = Number(params.id);

  const { data: schema = [], isLoading: schemaLoading } = useQuery({
    queryKey: ["schema", connectionId],
    queryFn: () => fetchSchema(connectionId)
  });

  const { data: permissions = [], isLoading: permsLoading } = useQuery({
    queryKey: ["permissions", connectionId],
    queryFn: () => fetchPermissions(connectionId)
  });

  const updateMutation = useMutation({
    mutationFn: (updates: any[]) => updatePermissions(connectionId, updates),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["permissions", connectionId] });
      alert("Permissions updated successfully!");
    }
  });

  const [localUpdates, setLocalUpdates] = useState<any>({});

  if (schemaLoading || permsLoading) return <div className="p-8">Loading...</div>;

  const isTableQueryable = (tableName: string) => {
    if (localUpdates[tableName] !== undefined) return localUpdates[tableName];
    const perm = permissions.find((p: any) => p.table_name === tableName && p.column_name === null);
    return perm ? perm.is_queryable : true; // default true
  };

  const isColumnQueryable = (tableName: string, colName: string) => {
    const key = `${tableName}.${colName}`;
    if (localUpdates[key] !== undefined) return localUpdates[key];
    const perm = permissions.find((p: any) => p.table_name === tableName && p.column_name === colName);
    return perm ? perm.is_queryable : true;
  };

  const toggleTable = (tableName: string) => {
    setLocalUpdates({ ...localUpdates, [tableName]: !isTableQueryable(tableName) });
  };

  const toggleColumn = (tableName: string, colName: string) => {
    const key = `${tableName}.${colName}`;
    setLocalUpdates({ ...localUpdates, [key]: !isColumnQueryable(tableName, colName) });
  };

  const handleSave = () => {
    const updates = Object.keys(localUpdates).map(key => {
      if (key.includes('.')) {
        const [table, col] = key.split('.');
        return { table_name: table, column_name: col, is_queryable: localUpdates[key] };
      }
      return { table_name: key, column_name: null, is_queryable: localUpdates[key] };
    });
    updateMutation.mutate(updates);
  };

  return (
    <div className="p-8 max-w-5xl mx-auto flex flex-col gap-6">
      <div className="flex items-center gap-4 justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => router.back()} className="text-gray-500 hover:text-black">
            <ArrowLeft className="w-5 h-5" />
          </button>
          <Shield className="w-8 h-8 text-blue-600" />
          <h1 className="text-2xl font-bold">Data Access Permissions</h1>
        </div>
        <button 
          onClick={handleSave}
          disabled={Object.keys(localUpdates).length === 0 || updateMutation.isPending}
          className="bg-blue-600 text-white px-4 py-2 rounded flex items-center gap-2 hover:bg-blue-700 disabled:opacity-50"
        >
          {updateMutation.isPending ? <Loader2 className="w-4 h-4 animate-spin" /> : <Save className="w-4 h-4" />}
          Save Changes
        </button>
      </div>
      
      <p className="text-gray-600 text-sm">
        Control which tables and columns are accessible to the AI Text-to-SQL engine. Unchecking an item will cause the SQL Validator to block any generated queries attempting to access it.
      </p>

      <div className="flex flex-col gap-6">
        {schema.map((table: any) => (
          <div key={table.name} className="border rounded-lg bg-white overflow-hidden shadow-sm">
            <div className="bg-gray-50 px-4 py-3 border-b flex justify-between items-center">
              <h3 className="font-semibold text-lg">{table.name}</h3>
              <label className="flex items-center gap-2 cursor-pointer text-sm font-medium">
                <input 
                  type="checkbox" 
                  checked={isTableQueryable(table.name)}
                  onChange={() => toggleTable(table.name)}
                  className="w-4 h-4 text-blue-600"
                />
                Allow AI Query Access
              </label>
            </div>
            
            {isTableQueryable(table.name) && (
              <div className="p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {table.columns.map((col: any) => (
                  <div key={col.name} className="flex items-center justify-between p-2 border rounded hover:bg-gray-50">
                    <div>
                      <span className="font-medium text-sm">{col.name}</span>
                      <span className="text-xs text-gray-500 ml-2">{col.type}</span>
                    </div>
                    <input 
                      type="checkbox" 
                      checked={isColumnQueryable(table.name, col.name)}
                      onChange={() => toggleColumn(table.name, col.name)}
                      className="w-4 h-4 text-blue-600"
                    />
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
