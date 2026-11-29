import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { POSComparisonItem } from '../../types/Comparison';
import getChartTheme from '../../styles/chartTheme';

interface POSComparisonChartProps {
  posComparison: POSComparisonItem[];
  paper1Title: string;
  paper2Title: string;
}

export const POSComparisonChart: React.FC<POSComparisonChartProps> = ({
  posComparison,
  paper1Title,
  paper2Title,
}) => {
  const ct = getChartTheme();

  const chartData = posComparison.map((item) => ({
    pos_tag: item.pos_tag,
    PaperA: item.paper_1_count,
    PaperB: item.paper_2_count,
  }));

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="border-b border-outline-variant pb-2.5">
        <h3 className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center space-x-2">
          <span className="w-2 h-2 rounded-full bg-primary"></span>
          <span>Part-of-Speech (POS) Distribution Comparison</span>
        </h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
          Side-by-side grammatical tag counts (Nouns, Verbs, Adjectives, Adverbs, Proper Nouns)
        </p>
      </div>

      {chartData.length === 0 ? (
        <p className="text-ui-label-sm font-ui text-on-surface-variant italic py-2">
          No POS comparison data available.
        </p>
      ) : (
        <div className="w-full h-72 font-mono pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} opacity={0.6} />
              <XAxis dataKey="pos_tag" stroke={ct.text} tick={{ fontSize: 10 }} />
              <YAxis stroke={ct.text} tick={{ fontSize: 10 }} />
              <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
              <Legend
                formatter={(value) =>
                  value === 'PaperA' ? paper1Title : paper2Title
                }
                wrapperStyle={ct.legendStyle}
              />
              <Bar dataKey="PaperA" fill={ct.primary} name="PaperA" radius={[2, 2, 0, 0]} />
              <Bar dataKey="PaperB" fill={ct.secondary} name="PaperB" radius={[2, 2, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
};

export default POSComparisonChart;
