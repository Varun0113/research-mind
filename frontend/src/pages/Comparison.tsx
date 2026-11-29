import React from 'react';
import { useNavigate } from 'react-router-dom';
import PageWrapper from '../components/layout/PageWrapper';

import ComparisonError from '../components/comparison/ComparisonError';
import EmptyComparison from '../components/comparison/EmptyComparison';
import EntityOverlapTable from '../components/comparison/EntityOverlapTable';
import LoadingComparison from '../components/comparison/LoadingComparison';
import PaperSelector from '../components/comparison/PaperSelector';
import POSComparisonChart from '../components/comparison/POSComparisonChart';
import SharedKeywordsList from '../components/comparison/SharedKeywordsList';
import SimilarityBanner from '../components/comparison/SimilarityBanner';
import StatisticsComparisonCard from '../components/comparison/StatisticsComparisonCard';
import TopicAlignmentCard from '../components/comparison/TopicAlignmentCard';
import UniqueKeywordsList from '../components/comparison/UniqueKeywordsList';

import { usePapers } from '../store/PapersContext';

export const ComparisonPage: React.FC = () => {
  const navigate = useNavigate();
  const {
    papers,
    selectedComparisonPapers,
    setSelectedComparisonPapers,
    comparisonLoading,
    comparisonError,
    activeComparison,
    fetchComparison,
  } = usePapers();

  const handleSelectPaper1 = (paperId: string) => {
    setSelectedComparisonPapers([paperId, selectedComparisonPapers[1]]);
  };

  const handleSelectPaper2 = (paperId: string) => {
    setSelectedComparisonPapers([selectedComparisonPapers[0], paperId]);
  };

  const handleRunComparison = () => {
    if (selectedComparisonPapers[0] && selectedComparisonPapers[1]) {
      fetchComparison(selectedComparisonPapers[0], selectedComparisonPapers[1]);
    }
  };

  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="space-y-1 border-b border-outline-variant pb-3">
          <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
            <span className="material-symbols-outlined text-primary text-[24px]">compare_arrows</span>
            Paper Comparison Workspace
          </h2>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Compare two uploaded PDF documents for Cosine similarity, Jaccard keyword overlap, spaCy entity overlap, and topic alignment.
          </p>
        </div>

        {/* Paper Selector */}
        <PaperSelector
          papers={papers}
          selectedPaper1Id={selectedComparisonPapers[0]}
          selectedPaper2Id={selectedComparisonPapers[1]}
          onSelectPaper1={handleSelectPaper1}
          onSelectPaper2={handleSelectPaper2}
          onRunComparison={handleRunComparison}
          isLoading={comparisonLoading}
        />

        {/* Comparison State */}
        {comparisonLoading ? (
          <LoadingComparison />
        ) : comparisonError ? (
          <ComparisonError error={comparisonError} onRetry={handleRunComparison} />
        ) : activeComparison ? (
          <div className="space-y-6">
            <SimilarityBanner
              scores={activeComparison.similarity_scores}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />

            <SharedKeywordsList
              sharedKeywords={activeComparison.keyword_comparison.shared_keywords}
              overlapPercentage={activeComparison.keyword_comparison.overlap_percentage}
            />

            <UniqueKeywordsList
              uniqueToPaper1={activeComparison.keyword_comparison.unique_to_paper_1}
              uniqueToPaper2={activeComparison.keyword_comparison.unique_to_paper_2}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />

            <EntityOverlapTable
              entityOverlap={activeComparison.entity_overlap}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />

            <POSComparisonChart
              posComparison={activeComparison.pos_comparison}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />

            <TopicAlignmentCard
              topicAlignment={activeComparison.topic_alignment}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />

            <StatisticsComparisonCard
              statistics={activeComparison.statistics_comparison}
              sections={activeComparison.section_comparison}
              paper1Title={activeComparison.paper_1_title}
              paper2Title={activeComparison.paper_2_title}
            />
          </div>
        ) : (
          <EmptyComparison
            paperCount={papers.length}
            onSelectUpload={() => navigate('/upload')}
          />
        )}
      </div>
    </PageWrapper>
  );
};

export default ComparisonPage;
