import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { WordFreqItem } from '../../types/Analysis';
import getChartTheme from '../../styles/chartTheme';

interface POSTagChartProps {
  posDistribution: Record<string, number>;
  topWords: WordFreqItem[];
}

export const POSTagChart: React.FC<POSTagChartProps> = ({
  posDistribution,
  topWords,
}) => {
  const ct = getChartTheme();

  const posData = Object.entries(posDistribution).map(([pos, count]) => ({
    pos,
    count,
  })).sort((a, b) => b.count - a.count);

  const wordData = topWords.slice(0, 15).map((w) => ({
    word: w.word,
    count: w.count,
  }));

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
      {/* POS Bar Chart */}
      <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
        <div className="flex items-center space-x-3 border-b border-outline-variant pb-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">bar_chart</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
              POS Tag Distribution
            </h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Grammatical parts of speech frequency breakdown
            </p>
          </div>
        </div>

        <div className="h-64 w-full font-mono pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={posData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} opacity={0.6} />
              <XAxis dataKey="pos" stroke={ct.text} tick={{ fontSize: 10 }} />
              <YAxis stroke={ct.text} tick={{ fontSize: 10 }} />
              <Tooltip
                contentStyle={ct.tooltipStyle}
                itemStyle={ct.itemStyle}
                labelStyle={ct.labelStyle}
                formatter={(val: number) => [`${val} occurrences`, 'Count']}
              />
              <Bar dataKey="count" radius={[2, 2, 0, 0]}>
                {posData.map((entry, index) => (
                  <Cell
                    key={`cell-${index}`}
                    fill={ct.posColors[entry.pos] || ct.primary}
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Word Frequency Chart */}
      <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
        <div className="flex items-center space-x-3 border-b border-outline-variant pb-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-secondary shrink-0">
            <span className="material-symbols-outlined text-[20px]">format_align_left</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
              Word Frequency Chart
            </h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Top 15 lemmatized token frequencies
            </p>
          </div>
        </div>

        <div className="h-64 w-full font-mono pt-2">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={wordData}
              layout="vertical"
              margin={{ top: 5, right: 15, left: 35, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} opacity={0.6} />
              <XAxis type="number" stroke={ct.text} tick={{ fontSize: 10 }} />
              <YAxis
                type="category"
                dataKey="word"
                stroke={ct.text}
                tick={{ fontSize: 10 }}
                width={80}
              />
              <Tooltip
                contentStyle={ct.tooltipStyle}
                itemStyle={ct.itemStyle}
                labelStyle={ct.labelStyle}
                formatter={(val: number) => [`${val} times`, 'Frequency']}
              />
              <Bar dataKey="count" fill={ct.secondary} radius={[0, 2, 2, 0]} barSize={12} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

export default POSTagChart;
