import React from 'react';
import { useNavigate } from 'react-router-dom';
import PageWrapper from '../components/layout/PageWrapper';
import Card from '../components/shared/Card';
import Button from '../components/shared/Button';

import EntityDonut from '../components/charts/EntityDonut';
import KeywordChart from '../components/charts/KeywordChart';
import POSChart from '../components/charts/POSChart';
import SimilarityHeatmap from '../components/charts/SimilarityHeatmap';
import SimilarityRadar from '../components/charts/SimilarityRadar';
import StatisticsOverview from '../components/charts/StatisticsOverview';
import TopicChart from '../components/charts/TopicChart';
import WordFrequencyChart from '../components/charts/WordFrequencyChart';

import { useAnalysis } from '../hooks/useAnalysis';
import { usePapers } from '../store/PapersContext';

export const VisualizationsPage: React.FC = () => {
  const navigate = useNavigate();
  const { papers, activePaperId, setActivePaper, activeComparison } = usePapers();
  const { analysis } = useAnalysis();

  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-outline-variant pb-3">
          <div className="space-y-1">
            <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
              <span className="material-symbols-outlined text-primary text-[24px]">bar_chart</span>
              Interactive Visualizations Workspace
            </h2>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Interactive Recharts data plots for word occurrence, TF-IDF keyphrase density, Gensim LDA topic weights, and spaCy grammar breakdown.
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

        {/* Charts Content */}
        {!activePaperId || !analysis ? (
          <Card variant="surface" className="p-12 text-center space-y-4">
            <span className="material-symbols-outlined text-outline text-[32px]">analytics</span>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">No Paper Selected for Charts</h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
              Please select or upload a PDF research paper to render interactive visualization plots.
            </p>
            {papers.length > 0 ? (
              <Button
                variant="primary"
                size="md"
                onClick={() => setActivePaper(papers[0].paper_id)}
              >
                Select "{papers[0].title || papers[0].filename}"
              </Button>
            ) : (
              <Button
                variant="primary"
                size="md"
                onClick={() => navigate('/upload')}
              >
                Upload First PDF
              </Button>
            )}
          </Card>
        ) : (
          <div className="space-y-6">
            <StatisticsOverview
              data={{
                paper_id: analysis.paper_id,
                title: analysis.title,
                page_count: analysis.page_count,
                word_count: analysis.word_count,
                sentence_count: analysis.sentence_count,
                unique_words: analysis.statistics.unique_words || 0,
                vocabulary_density: Number(
                  (
                    ((analysis.statistics.unique_words || 0) / (analysis.word_count || 1)) *
                    100
                  ).toFixed(2)
                ),
                avg_word_length: analysis.statistics.avg_sentence_length || 0,
                processing_time_ms: analysis.processing_time_ms,
              }}
            />

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              <WordFrequencyChart
                data={analysis.top_words.map((w) => ({ word: w.word, count: w.count }))}
              />
              <KeywordChart
                data={analysis.keywords.map((k) => ({ keyword: k.keyword, score: k.score }))}
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              <POSChart
                data={Object.entries(analysis.pos_distribution).map(([pos, count]) => ({
                  pos,
                  count,
                  percentage: Number(
                    ((count / (analysis.token_count || 1)) * 100).toFixed(2)
                  ),
                }))}
              />
              <TopicChart
                data={analysis.topics.map((t) => ({
                  topic_id: t.topic_id,
                  topic_name: `Topic #${t.topic_id + 1}`,
                  keywords: t.keywords,
                  weight: t.weight || 1.0,
                }))}
              />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              <EntityDonut entities={analysis.entities} />
              {activeComparison ? (
                <SimilarityRadar
                  data={[
                    {
                      metric: 'Keyword Jaccard',
                      score: Number((activeComparison.similarity_scores.jaccard * 100).toFixed(1)),
                      fullMark: 100,
                    },
                    {
                      metric: 'Cosine Similarity',
                      score: Number((activeComparison.similarity_scores.cosine * 100).toFixed(1)),
                      fullMark: 100,
                    },
                    {
                      metric: 'Overall Alignment',
                      score: Number((activeComparison.similarity_scores.overall * 100).toFixed(1)),
                      fullMark: 100,
                    },
                    {
                      metric: 'Keyword Overlap',
                      score: Number(activeComparison.keyword_comparison.overlap_percentage.toFixed(1)),
                      fullMark: 100,
                    },
                  ]}
                  paper1Title={activeComparison.paper_1_title}
                  paper2Title={activeComparison.paper_2_title}
                />
              ) : (
                <SimilarityHeatmap
                  paper1Title={analysis.title}
                  paper2Title="N/A"
                  jaccard={0.75}
                  cosine={0.82}
                  topicAlignment={0.6}
                />
              )}
            </div>
          </div>
        )}
      </div>
    </PageWrapper>
  );
};

export default VisualizationsPage;
