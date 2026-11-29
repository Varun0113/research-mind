import React, { useState } from 'react';
import { usePapers } from '../../store/PapersContext';
import { ExportFormat } from '../../types/Export';
import ExportButton from './ExportButton';
import ExportFormatSelector from './ExportFormatSelector';
import Badge from '../shared/Badge';

export const ExportPanel: React.FC = () => {
  const {
    activePaperId,
    papers,
    activeAnalysis,
    activeComparison,
    exportLoading,
    exportStage,
    exportError,
    downloadExport,
  } = usePapers();

  const [selectedFormat, setSelectedFormat] = useState<ExportFormat>('pdf');
  const [includeComparison, setIncludeComparison] = useState<boolean>(true);

  const activePaper = papers.find((p) => p.paper_id === activePaperId);

  const handleDownload = () => {
    if (activePaperId) {
      downloadExport(activePaperId, selectedFormat, includeComparison && !!activeComparison);
    }
  };

  if (!activePaperId || !activeAnalysis) {
    return (
      <div className="bg-surface-container border border-outline-variant rounded p-10 text-center space-y-3 max-w-lg mx-auto my-8">
        <div className="w-12 h-12 rounded bg-surface-container-high border border-outline-variant text-primary mx-auto flex items-center justify-center">
          <span className="material-symbols-outlined text-[24px]">assessment</span>
        </div>
        <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">No Paper Selected for Export</h3>
        <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
          Please select an uploaded paper from your Library to generate and preview downloadable analysis reports.
        </p>
      </div>
    );
  }

  const currentDate = new Date().toLocaleDateString('en-US', {
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  });

  return (
    <div className="space-y-6 pb-8">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div>
          <h2 className="text-headline-md font-headline font-semibold text-on-surface">
            Analysis Report Preview
          </h2>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Export structured NLP intelligence reports in PDF, CSV, DOCX, or JSON formats
          </p>
        </div>

        {exportError && (
          <Badge variant="danger" size="md">
            {exportError}
          </Badge>
        )}
      </div>

      {/* Format Selection Cards */}
      <div className="space-y-2.5">
        <h4 className="text-ui-label-sm font-mono font-semibold uppercase tracking-wider text-on-surface-variant">
          Select Output Format
        </h4>
        <ExportFormatSelector
          selectedFormat={selectedFormat}
          onSelectFormat={setSelectedFormat}
        />
      </div>

      {/* Include Comparison Checkbox */}
      {activeComparison && (
        <div className="bg-surface-container p-3.5 rounded border border-outline-variant flex items-center space-x-3">
          <input
            type="checkbox"
            id="inc-comp"
            checked={includeComparison}
            onChange={(e) => setIncludeComparison(e.target.checked)}
            className="w-4 h-4 rounded border-outline-variant bg-surface text-primary focus:ring-primary cursor-pointer"
          />
          <label htmlFor="inc-comp" className="text-ui-label-sm font-ui text-on-surface cursor-pointer">
            Append comparison analytics against <span className="font-semibold text-secondary">{activeComparison.paper_2_title}</span> to the report
          </label>
        </div>
      )}

      {/* Editorial Report Document Preview */}
      <div className="bg-surface-container border border-outline-variant rounded p-6 sm:p-8 space-y-6 max-w-4xl mx-auto shadow-xl">
        {/* Report Header */}
        <div className="border-b border-outline-variant pb-5 space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-[10px] font-mono font-semibold uppercase tracking-wider text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
              ResearchMind Intelligence Report
            </span>
            <span className="text-mono-label font-mono text-[11px] text-on-surface-variant">
              Generated: {currentDate}
            </span>
          </div>

          <h1 className="text-headline-lg font-headline font-bold text-on-surface">
            {activeAnalysis.title || activePaper?.title || activePaper?.filename}
          </h1>

          <div className="flex flex-wrap items-center gap-3 text-mono-label font-mono text-[11px] text-on-surface-variant pt-1">
            <span>Pages: {activePaper?.page_count || 1}</span>
            <span>•</span>
            <span>Words: ~{activeAnalysis.statistics.word_count.toLocaleString()}</span>
            <span>•</span>
            <span>Lexical Diversity: {(activeAnalysis.statistics.lexical_diversity * 100).toFixed(1)}%</span>
            <span>•</span>
            <span>Reading Time: {activeAnalysis.statistics.reading_time_minutes} min</span>
          </div>
        </div>

        {/* Section 1: Executive Extractive Summary */}
        <div className="space-y-2.5">
          <h3 className="text-ui-label-md font-headline font-semibold text-primary uppercase tracking-wider">
            1. Executive Extractive Summary
          </h3>
          <p className="font-serif text-content-body text-on-surface text-[15px] leading-relaxed bg-surface-container-low p-4 rounded border border-outline-variant/60">
            {activeAnalysis.extracted_summary?.summary_text || activeAnalysis.summary}
          </p>
        </div>

        {/* Section 2: Top Keywords & Domain Concepts */}
        <div className="space-y-2.5">
          <h3 className="text-ui-label-md font-headline font-semibold text-secondary uppercase tracking-wider">
            2. Core TF-IDF Keywords
          </h3>
          <div className="flex flex-wrap gap-1.5">
            {activeAnalysis.keywords.slice(0, 15).map((kw, idx) => (
              <span
                key={idx}
                className="px-2.5 py-1 rounded text-xs font-mono bg-surface-container-low text-on-surface border border-outline-variant"
              >
                <span className="text-secondary font-semibold mr-1">#{idx + 1}</span>
                {kw.keyword}
                <span className="ml-1.5 text-[10px] text-on-surface-variant">({kw.score.toFixed(3)})</span>
              </span>
            ))}
          </div>
        </div>

        {/* Section 3: Topic Modeling Overview */}
        <div className="space-y-2.5">
          <h3 className="text-ui-label-md font-headline font-semibold text-tertiary uppercase tracking-wider">
            3. LDA Topic Clusters
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            {activeAnalysis.topics.map((t) => (
              <div key={t.topic_id} className="p-3 rounded bg-surface-container-low border border-outline-variant space-y-1">
                <div className="flex justify-between text-xs font-mono font-semibold">
                  <span className="text-on-surface">Topic #{t.topic_id}</span>
                  <span className="text-tertiary">{(t.weight * 100).toFixed(0)}% Weight</span>
                </div>
                <p className="text-xs font-serif text-on-surface-variant">
                  {t.keywords.join(', ')}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Section 4: Named Entity Recognition */}
        <div className="space-y-2.5">
          <h3 className="text-ui-label-md font-headline font-semibold text-primary uppercase tracking-wider">
            4. Named Entity Extractions
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
            {Object.entries(activeAnalysis.entities)
              .filter(([_, items]) => items && items.length > 0)
              .slice(0, 6)
              .map(([label, items]) => (
                <div key={label} className="p-2.5 rounded bg-surface-container-low border border-outline-variant space-y-1">
                  <div className="font-mono text-[10px] font-bold text-primary uppercase">{label} ({items.length})</div>
                  <p className="text-[11px] font-serif text-on-surface truncate">
                    {items.slice(0, 4).join(', ')}
                  </p>
                </div>
              ))}
          </div>
        </div>
      </div>

      {/* Sticky Bottom Action Bar */}
      <div className="sticky bottom-4 z-20 bg-surface-container-high border border-outline-variant rounded p-4 flex items-center justify-between shadow-2xl max-w-4xl mx-auto">
        <div className="font-ui text-ui-label-sm text-on-surface">
          Ready to export report as <strong className="font-mono text-primary uppercase">{selectedFormat}</strong>
        </div>
        <ExportButton
          format={selectedFormat}
          onClick={handleDownload}
          isLoading={exportLoading}
          stageText={exportStage}
        />
      </div>
    </div>
  );
};

export default ExportPanel;
