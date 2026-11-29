import React from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { WordFreqData } from '../../types/Visualization';
import getChartTheme from '../../styles/chartTheme';

interface WordFrequencyChartProps {
  data: WordFreqData[];
}

export const WordFrequencyChart: React.FC<WordFrequencyChartProps> = ({ data }) => {
  const ct = getChartTheme();

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">Top Word Frequencies</h3>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">Token Frequency</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ top: 10, right: 20, left: 35, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} horizontal={false} opacity={0.6} />
            <XAxis type="number" stroke={ct.text} fontSize={10} />
            <YAxis dataKey="word" type="category" stroke={ct.text} fontSize={10} width={80} />
            <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
            <Bar dataKey="count" fill={ct.secondary} radius={[0, 2, 2, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default WordFrequencyChart;
