import React from 'react';
import { Cell, Legend, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts';
import getChartTheme from '../../styles/chartTheme';

interface EntityDonutProps {
  entities: Record<string, string[]>;
}

export const EntityDonut: React.FC<EntityDonutProps> = ({ entities }) => {
  const ct = getChartTheme();

  const data = Object.entries(entities)
    .filter(([_, items]) => items && items.length > 0)
    .map(([label, items]) => ({
      name: label,
      value: items.length,
    }));

  if (data.length === 0) {
    return (
      <div className="bg-surface-container border border-outline-variant rounded p-5 text-center text-xs text-on-surface-variant font-ui">
        No Named Entities available for chart rendering.
      </div>
    );
  }

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">NER Entity Distribution</h3>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">Donut Chart</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={55}
              outerRadius={80}
              paddingAngle={4}
              dataKey="value"
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={ct.colors[index % ct.colors.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
            <Legend verticalAlign="bottom" height={36} iconType="circle" wrapperStyle={ct.legendStyle} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default EntityDonut;
