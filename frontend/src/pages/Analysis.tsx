import React from 'react';
import { useNavigate } from 'react-router-dom';
import PageWrapper from '../components/layout/PageWrapper';
import AnalysisError from '../components/analysis/AnalysisError';
import EmptyAnalysis from '../components/analysis/EmptyAnalysis';
import EntityTable from '../components/analysis/EntityTable';
import KeywordBadges from '../components/analysis/KeywordBadges';
import LoadingAnalysis from '../components/analysis/LoadingAnalysis';
import POSTagChart from '../components/analysis/POSTagChart';
import SectionViewer from '../components/analysis/SectionViewer';
import StatisticsCard from '../components/analysis/StatisticsCard';
import SummaryCard from '../components/analysis/SummaryCard';
import TopicCard from '../components/analysis/TopicCard';
import Card from '../components/shared/Card';

import { useAnalysis } from '../hooks/useAnalysis';
import { usePapers } from '../store/PapersContext';

export const AnalysisPage: React.FC = () => {
  const navigate = useNavigate();
  const { papers, activePaperId, setActivePaper } = usePapers();
  const { analysis, loading, error, refetch } = useAnalysis();

  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-outline-variant pb-3">
          <div>
            <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
              <span className="material-symbols-outlined text-primary text-[24px]">analytics</span>
              NLP Analytics Workspace
            </h2>
            <p className="text-ui-label-sm font-ui text-on-surface-variant mt-0.5">
              Systematic extraction, spaCy NER classification, TF-IDF keywords, and LDA topic clusters.
            </p>
          </div>

          {papers.length > 1 && activePaperId && (
            <div className="flex items-center space-x-2 shrink-0">
              <span className="text-ui-label-sm font-ui text-on-surface-variant">Switch Paper:</span>
              <select
                value={activePaperId}
                onChange={(e) => setActivePaper(e.target.value)}
                className="bg-surface-container-low border border-outline-variant text-on-surface text-ui-label-sm font-ui rounded px-3 py-1.5 focus:outline-none focus:border-primary transition-colors cursor-pointer"
              >
                {papers.map((p) => (
                  <option key={p.paper_id} value={p.paper_id}>
                    {p.title || p.filename}
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Content State */}
        {!activePaperId ? (
          <EmptyAnalysis onSelectUpload={() => navigate('/upload')} />
        ) : loading ? (
          <LoadingAnalysis />
        ) : error ? (
          <AnalysisError error={error} onRetry={refetch} />
        ) : analysis ? (
          <div className="space-y-6">
            {/* Active Paper Header Banner */}
            <Card variant="surface" className="flex flex-col md:flex-row md:items-center justify-between gap-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] uppercase font-mono font-semibold tracking-wider text-primary bg-primary/10 px-2.5 py-0.5 rounded border border-primary/20">
                    Active Analysis Document
                  </span>
                  <span className="text-[10px] text-on-surface-variant font-mono">
                    {analysis.processing_time_ms} ms pipeline
                  </span>
                </div>
                <h3 className="text-headline-sm font-headline font-bold text-on-surface mt-1.5 tracking-tight">
                  {analysis.title}
                </h3>
                <p className="text-mono-label text-[11px] text-on-surface-variant mt-0.5 font-mono">
                  Paper ID: {analysis.paper_id} • {analysis.page_count} pages •{' '}
                  {analysis.word_count.toLocaleString()} words
                </p>
              </div>
            </Card>

            <StatisticsCard
              statistics={analysis.statistics}
              pageCount={analysis.page_count}
              documentStats={analysis.document_stats}
            />

            <SummaryCard
              summary={analysis.summary}
              paperTitle={analysis.title}
              extractedSummary={analysis.extracted_summary}
            />

            <KeywordBadges keywords={analysis.keywords} />

            <EntityTable
              entities={analysis.entities}
              richEntities={analysis.rich_entities}
            />

            <POSTagChart
              posDistribution={analysis.pos_distribution}
              topWords={analysis.top_words}
            />

            <TopicCard topics={analysis.topics} />

            <SectionViewer sections={analysis.sections} />
          </div>
        ) : null}
      </div>
    </PageWrapper>
  );
};

export default AnalysisPage;
