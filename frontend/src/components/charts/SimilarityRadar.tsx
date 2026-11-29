import React from 'react';
import { PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer, Tooltip } from 'recharts';
import getChartTheme from '../../styles/chartTheme';

interface SimilarityRadarProps {
  data: { metric: string; score: number; fullMark: number }[];
  paper1Title?: string;
  paper2Title?: string;
}

export const SimilarityRadar: React.FC<SimilarityRadarProps> = ({
  data,
  paper1Title,
  paper2Title,
}) => {
  const ct = getChartTheme();

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-3">
      <div className="flex items-center justify-between border-b border-outline-variant pb-2">
        <div>
          <h3 className="text-ui-label-md font-headline font-semibold text-on-surface">Similarity Dimensions Radar</h3>
          {paper1Title && paper2Title && (
            <p className="text-[11px] font-ui text-on-surface-variant truncate max-w-sm">
              {paper1Title} vs {paper2Title}
            </p>
          )}
        </div>
        <span className="text-[10px] font-mono text-on-surface-variant uppercase">Radar Chart</span>
      </div>

      <div className="h-64 w-full font-mono">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart cx="50%" cy="50%" outerRadius={80} data={data}>
            <PolarGrid stroke={ct.grid} opacity={0.6} />
            <PolarAngleAxis dataKey="metric" stroke={ct.text} tick={{ fontSize: 10 }} />
            <PolarRadiusAxis angle={30} domain={[0, 100]} stroke={ct.grid} tick={{ fontSize: 9 }} />
            <Radar name="Similarity" dataKey="score" stroke={ct.primary} fill={ct.primary} fillOpacity={0.35} />
            <Tooltip contentStyle={ct.tooltipStyle} itemStyle={ct.itemStyle} labelStyle={ct.labelStyle} />
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default SimilarityRadar;
