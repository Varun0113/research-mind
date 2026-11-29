import React from 'react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import getChartTheme from '../../styles/chartTheme';

interface POSStackedBarProps {
  data: any[];
}

export const POSStackedBar: React.FC<POSStackedBarProps> = ({ data }) => {
  const ct = getChartTheme();

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">POS Stacked Distribution</h3>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">Normalized</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 10, right: 10, left: -20, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} opacity={0.6} />
            <XAxis dataKey="name" stroke={ct.text} fontSize={10} />
            <YAxis stroke={ct.text} fontSize={10} />
            <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
            <Legend wrapperStyle={ct.legendStyle} />
            <Bar dataKey="NOUN" stackId="a" fill={ct.posColors.NOUN} />
            <Bar dataKey="VERB" stackId="a" fill={ct.posColors.VERB} />
            <Bar dataKey="ADJ" stackId="a" fill={ct.posColors.ADJ} />
            <Bar dataKey="ADV" stackId="a" fill={ct.posColors.ADV} />
            <Bar dataKey="PROPN" stackId="a" fill={ct.posColors.PROPN} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default POSStackedBar;
