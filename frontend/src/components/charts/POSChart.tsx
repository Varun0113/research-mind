import React from 'react';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { POSData } from '../../types/Visualization';
import getChartTheme from '../../styles/chartTheme';

interface POSChartProps {
  data: POSData[];
}

export const POSChart: React.FC<POSChartProps> = ({ data }) => {
  const ct = getChartTheme();

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">Universal POS Tag Distribution</h3>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">POS Tokens</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} vertical={false} opacity={0.6} />
            <XAxis dataKey="pos" stroke={ct.text} fontSize={10} />
            <YAxis stroke={ct.text} fontSize={10} />
            <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
            <Bar dataKey="count" radius={[2, 2, 0, 0]}>
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={ct.posColors[entry.pos] || ct.colors[index % ct.colors.length]}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default POSChart;
