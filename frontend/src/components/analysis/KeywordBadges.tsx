import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { KeywordItem } from '../../types/Analysis';
import getChartTheme from '../../styles/chartTheme';

interface KeywordBadgesProps {
  keywords: KeywordItem[];
}

export const KeywordBadges: React.FC<KeywordBadgesProps> = ({ keywords }) => {
  const ct = getChartTheme();

  const chartData = keywords.slice(0, 10).map((k) => ({
    keyword: k.keyword.length > 14 ? `${k.keyword.slice(0, 12)}...` : k.keyword,
    fullKeyword: k.keyword,
    score: Number(k.score.toFixed(4)),
  }));

  const getKeywordChipStyle = (index: number) => {
    if (index < 3) {
      // Primary keyword tier: strong lavender
      return 'bg-primary/15 text-primary border-primary/30 font-semibold';
    } else if (index < 8) {
      // Secondary keyword tier: muted violet
      return 'bg-secondary-soft text-on-surface border-outline';
    } else {
      // Low-priority: neutral surface
      return 'bg-surface-container-low text-on-surface-variant border-outline-variant';
    }
  };

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-5">
      <div className="flex items-center space-x-3 border-b border-outline-variant pb-3">
        <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
          <span className="material-symbols-outlined text-[20px]">key</span>
        </div>
        <div>
          <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
            TF-IDF Keywords
          </h3>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Top extracted key phrases ranked by mathematical weight
          </p>
        </div>
      </div>

      {/* Keyword Badges Grid */}
      <div className="flex flex-wrap gap-1.5 max-h-48 overflow-y-auto p-1">
        {keywords.map((kw, idx) => (
          <span
            key={idx}
            className={`inline-flex items-center px-2.5 py-1 rounded text-xs font-mono border transition-colors ${getKeywordChipStyle(idx)}`}
          >
            <span className={`mr-1.5 ${idx < 3 ? 'text-primary font-bold' : 'text-on-surface-variant'}`}>
              #{idx + 1}
            </span>
            {kw.keyword}
            <span className="ml-2 text-[10px] px-1.5 py-0.5 rounded bg-surface text-on-surface-variant border border-outline-variant font-mono">
              {kw.score.toFixed(3)}
            </span>
          </span>
        ))}
      </div>

      {/* Keyword Bar Chart */}
      {chartData.length > 0 && (
        <div className="pt-4 border-t border-outline-variant">
          <h4 className="text-ui-label-sm font-mono font-semibold text-on-surface-variant uppercase tracking-wider mb-3">
            Top 10 Keywords (TF-IDF Weight)
          </h4>
          <div className="h-56 w-full font-mono">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={chartData}
                layout="vertical"
                margin={{ top: 5, right: 20, left: 40, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke={ct.grid} opacity={0.6} />
                <XAxis type="number" stroke={ct.text} tick={{ fontSize: 10 }} />
                <YAxis
                  type="category"
                  dataKey="keyword"
                  stroke={ct.text}
                  tick={{ fontSize: 10 }}
                  width={100}
                />
                <Tooltip
                  contentStyle={ct.tooltipStyle}
                  itemStyle={ct.itemStyle}
                  labelStyle={ct.labelStyle}
                  formatter={(val: number) => [`${val}`, 'TF-IDF Weight']}
                  labelFormatter={(label, items) =>
                    items[0]?.payload?.fullKeyword || label
                  }
                />
                <Bar
                  dataKey="score"
                  fill={ct.primary}
                  radius={[0, 2, 2, 0]}
                  barSize={12}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
};

export default KeywordBadges;
