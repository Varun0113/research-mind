import React from 'react';
import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';
import { TopicData } from '../../types/Visualization';
import getChartTheme from '../../styles/chartTheme';

interface TopicChartProps {
  data: TopicData[];
}

export const TopicChart: React.FC<TopicChartProps> = ({ data }) => {
  const ct = getChartTheme();

  const chartData = (data || []).map((item, idx) => ({
    ...item,
    name: item.topic_name || `Topic #${item.topic_id ?? idx + 1}: ${item.keywords ? item.keywords.slice(0, 3).join(', ') : ''}`,
    weight: item.weight || 1,
  }));

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">LDA Topic Weights</h3>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">Pie Distribution</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={chartData}
              cx="50%"
              cy="50%"
              outerRadius={75}
              dataKey="weight"
              nameKey="name"
              label={({ name, percent }: { name: string; percent?: number }) => {
                const pct = typeof percent === 'number' ? (percent * 100).toFixed(0) : '0';
                const shortName = name.split(':')[0];
                return `${shortName} (${pct}%)`;
              }}
              labelLine={false}
            >
              {chartData.map((_, index) => (
                <Cell key={`cell-${index}`} fill={ct.colors[index % ct.colors.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value: unknown, name: unknown) => [
                `${typeof value === 'number' ? value.toFixed(2) : value}`,
                `${name}`,
              ]}
              contentStyle={ct.tooltipStyle}
              itemStyle={ct.itemStyle}
              labelStyle={ct.labelStyle}
            />
            <Legend verticalAlign="bottom" height={36} wrapperStyle={ct.legendStyle} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default TopicChart;
