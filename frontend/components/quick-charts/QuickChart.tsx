"use client"
import React, { useState } from 'react';
import { 
  BarChart, Bar, LineChart, Line, PieChart, Pie, AreaChart, Area, 
  XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, Cell 
} from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884d8'];

export function QuickChart({ data, columns }: { data: any[], columns: string[] }) {
  const [chartType, setChartType] = useState<'bar' | 'line' | 'pie' | 'area' | 'table'>('table');
  
  if (!data || data.length === 0) return null;

  // Simple heuristic: first column is usually category/x-axis, rest are numbers
  const xAxisKey = columns[0];
  const numericCols = columns.slice(1).filter(col => typeof data[0][col] === 'number');

  if (chartType === 'table' || numericCols.length === 0) {
    return (
      <div className="flex flex-col gap-4">
        <ChartSelector current={chartType} onChange={setChartType} hasNumbers={numericCols.length > 0} />
        <div className="border rounded">
           <table className="w-full text-sm text-left text-gray-500">
             <thead className="text-xs text-gray-700 uppercase bg-gray-50">
               <tr>
                 {columns.map(c => <th key={c} className="px-6 py-3">{c}</th>)}
               </tr>
             </thead>
             <tbody>
               {data.map((row, i) => (
                 <tr key={i} className="bg-white border-b">
                   {columns.map(c => <td key={c} className="px-6 py-4">{row[c]}</td>)}
                 </tr>
               ))}
             </tbody>
           </table>
        </div>
      </div>
    );
  }

  const renderChart = () => {
    switch (chartType) {
      case 'bar':
        return (
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xAxisKey} />
            <YAxis />
            <Tooltip />
            <Legend />
            {numericCols.map((col, i) => <Bar key={col} dataKey={col} fill={COLORS[i % COLORS.length]} />)}
          </BarChart>
        );
      case 'line':
        return (
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xAxisKey} />
            <YAxis />
            <Tooltip />
            <Legend />
            {numericCols.map((col, i) => <Line key={col} type="monotone" dataKey={col} stroke={COLORS[i % COLORS.length]} />)}
          </LineChart>
        );
      case 'area':
        return (
          <AreaChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey={xAxisKey} />
            <YAxis />
            <Tooltip />
            <Legend />
            {numericCols.map((col, i) => <Area key={col} type="monotone" dataKey={col} fill={COLORS[i % COLORS.length]} stroke={COLORS[i % COLORS.length]} />)}
          </AreaChart>
        );
      case 'pie':
        return (
          <PieChart>
            <Pie data={data} dataKey={numericCols[0]} nameKey={xAxisKey} cx="50%" cy="50%" outerRadius={100} label>
              {data.map((_, index) => <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />)}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        );
      default:
        return null;
    }
  };

  return (
    <div className="flex flex-col gap-4">
      <ChartSelector current={chartType} onChange={setChartType} hasNumbers={numericCols.length > 0} />
      <div className="h-[400px] w-full border rounded p-4 bg-white">
        <ResponsiveContainer width="100%" height="100%">
          {renderChart()}
        </ResponsiveContainer>
      </div>
    </div>
  );
}

function ChartSelector({ current, onChange, hasNumbers }: any) {
  const types = [
    { id: 'table', label: 'Table' },
    ...(hasNumbers ? [
      { id: 'bar', label: 'Bar' },
      { id: 'line', label: 'Line' },
      { id: 'area', label: 'Area' },
      { id: 'pie', label: 'Pie' }
    ] : [])
  ];

  return (
    <div className="flex gap-2">
      {types.map(t => (
        <button
          key={t.id}
          onClick={() => onChange(t.id)}
          className={`px-3 py-1 text-sm rounded ${current === t.id ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-700 hover:bg-gray-200'}`}
        >
          {t.label}
        </button>
      ))}
    </div>
  );
}
