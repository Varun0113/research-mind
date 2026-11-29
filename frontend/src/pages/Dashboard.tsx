import React, { useState, useEffect } from 'react';
import Navbar from '../components/layout/Navbar';
import Sidebar, { SidebarTab } from '../components/layout/Sidebar';
import Card, { CardTitle, CardHeader } from '../components/shared/Card';
import Button from '../components/shared/Button';
import Badge from '../components/shared/Badge';
import DropZone from '../components/upload/DropZone';
import PaperLibrary from '../components/upload/PaperLibrary';

import AnalysisError from '../components/analysis/AnalysisError';
import ArchitectureTab from '../components/analysis/ArchitectureTab';
import ConclusionTab from '../components/analysis/ConclusionTab';
import KeyFindingsTab from '../components/analysis/KeyFindingsTab';
import PaperStructureTree from '../components/analysis/PaperStructureTree';
import ResultsMetricsTab from '../components/analysis/ResultsMetricsTab';
import EmptyAnalysis from '../components/analysis/EmptyAnalysis';
import EntityTable from '../components/analysis/EntityTable';
import KeywordBadges from '../components/analysis/KeywordBadges';
import LoadingAnalysis from '../components/analysis/LoadingAnalysis';
import POSTagChart from '../components/analysis/POSTagChart';
import SectionViewer from '../components/analysis/SectionViewer';
import StatisticsCard from '../components/analysis/StatisticsCard';
import SummaryCard from '../components/analysis/SummaryCard';
import { PaperOverviewCard } from '../components/analysis/PaperOverviewCard';
import TopicCard from '../components/analysis/TopicCard';
import TopStatisticsOverview from '../components/analysis/TopStatisticsOverview';

import EntityDonut from '../components/charts/EntityDonut';
import KeywordChart from '../components/charts/KeywordChart';
import POSChart from '../components/charts/POSChart';
import SimilarityHeatmap from '../components/charts/SimilarityHeatmap';
import SimilarityRadar from '../components/charts/SimilarityRadar';
import StatisticsOverview from '../components/charts/StatisticsOverview';
import TopicChart from '../components/charts/TopicChart';
import WordFrequencyChart from '../components/charts/WordFrequencyChart';

import ChatPanel from '../components/chat/ChatPanel';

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

import ExportPanel from '../components/export/ExportPanel';

import { useAnalysis } from '../hooks/useAnalysis';
import { uploadPaper } from '../services/api';
import { usePapers } from '../store/PapersContext';
import { PaperMeta } from '../types/Paper';

interface DashboardProps {
  apiStatus?: string;
}

export const Dashboard: React.FC<DashboardProps> = ({ apiStatus = 'ok' }) => {
  const [activeTab, setActiveTab] = useState<SidebarTab>('overview');
  const [isMobileSidebarOpen, setIsMobileSidebarOpen] = useState<boolean>(false);
  const [isUploading, setIsUploading] = useState<boolean>(false);

  const {
    papers,
    addPaper,
    activePaperId,
    activeProcessingStatus,
    setActivePaper,
    reanalyzePaper,
    analysisCache,
    comparisonCache,
    selectedComparisonPapers,
    setSelectedComparisonPapers,
    comparisonLoading,
    comparisonError,
    activeComparison,
    fetchComparison,
  } = usePapers();

  const { analysis, loading, error, refetch } = useAnalysis();

  // Scroll to section when sub-tab is clicked in Analysis mode
  useEffect(() => {
    const subSections = [
      'summary',
      'keywords',
      'entities',
      'topics',
      'methodology',
      'architecture',
      'findings',
      'results',
      'conclusion',
    ];
    if (subSections.includes(activeTab)) {
      const el = document.getElementById(`section-${activeTab}`);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }
  }, [activeTab]);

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

  const handleUploadFiles = async (files: File[]) => {
    if (files.length === 0) return;
    setIsUploading(true);
    try {
      for (const file of files) {
        const meta: PaperMeta = await uploadPaper(file);
        addPaper(meta);
        setActivePaper(meta.paper_id);
      }
      setActiveTab('analytics');
    } catch {
      // Handled via state
    } finally {
      setIsUploading(false);
    }
  };

  // Live aggregated statistics across all uploaded papers & cached analyses
  const cachedAnalyses = Object.values(analysisCache);
  const cachedComparisons = Object.values(comparisonCache);

  const totalWords: number = papers.reduce((sum, p) => sum + (p.word_count || 0), 0);

  const topicCount: number =
    cachedAnalyses.length > 0
      ? cachedAnalyses.reduce((sum, a) => sum + (a.topics ? a.topics.length : 0), 0)
      : analysis
      ? analysis.topics.length
      : 0;

  const keywordCount: number =
    cachedAnalyses.length > 0
      ? cachedAnalyses.reduce((sum, a) => sum + (Array.isArray(a.keywords) ? a.keywords.length : 0), 0)
      : analysis
      ? Array.isArray(analysis.keywords)
        ? analysis.keywords.length
        : 0
      : 0;

  const entityCount: number =
    cachedAnalyses.length > 0
      ? cachedAnalyses.reduce((sum, a) => {
          if (!a.entities) return sum;
          return (
            sum +
            Object.values(a.entities).reduce(
              (eSum, list) => eSum + (Array.isArray(list) ? list.length : 0),
              0
            )
          );
        }, 0)
      : analysis && analysis.entities
      ? Object.values(analysis.entities).reduce(
          (sum, list) => sum + (Array.isArray(list) ? list.length : 0),
          0
        )
      : 0;

  const similarityScore: number | string =
    papers.length < 2
      ? 'N/A'
      : activeComparison
      ? activeComparison.similarity_scores.overall
      : cachedComparisons.length > 0
      ? cachedComparisons[0].similarity_scores.overall
      : 'N/A';

  const isAnalysisView =
    activeTab === 'analytics' ||
    activeTab === 'summary' ||
    activeTab === 'keywords' ||
    activeTab === 'entities' ||
    activeTab === 'topics' ||
    activeTab === 'methodology' ||
    activeTab === 'architecture' ||
    activeTab === 'findings' ||
    activeTab === 'results' ||
    activeTab === 'conclusion';

  return (
    <div className="h-screen w-full bg-background text-on-surface flex flex-col font-ui selection:bg-primary selection:text-on-primary overflow-hidden">
      {/* Fixed Header Navbar */}
      <Navbar
        apiStatus={apiStatus}
        activeTab={activeTab}
        onSelectTab={(tab) => setActiveTab(tab)}
        onToggleSidebar={() => setIsMobileSidebarOpen(!isMobileSidebarOpen)}
      />

      {/* Main Single-Page Shell */}
      <div className="mt-16 flex-1 flex w-full h-[calc(100vh-4rem)] overflow-hidden">
        {/* Fixed Collapsible Sidebar */}
        <Sidebar
          activeTab={activeTab}
          onSelectTab={(tab) => setActiveTab(tab)}
          paperCount={papers.length}
          isOpenMobile={isMobileSidebarOpen}
          onCloseMobile={() => setIsMobileSidebarOpen(false)}
        />

        {/* Dynamic Workspace Content Area with independent scrolling */}
        <main className="flex-1 h-full max-w-[1400px] w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 space-y-6 overflow-y-auto transition-all duration-200">
          {/* Backend Unavailable Alert Banner */}
          {apiStatus !== 'ok' && apiStatus !== 'connected' && (
            <div className="bg-error-container/20 border border-error/50 rounded-lg p-4 flex items-center justify-between gap-3 text-on-surface animate-in fade-in duration-200">
              <div className="flex items-center space-x-3">
                <span className="material-symbols-outlined text-error text-[24px]">cloud_off</span>
                <div>
                  <h4 className="text-ui-label font-bold text-error">Backend API Unavailable</h4>
                  <p className="text-ui-body-sm text-on-surface-variant">
                    Cannot connect to backend at <code className="font-mono text-xs bg-surface-container px-1 py-0.5 rounded">http://localhost:8000</code>. Please ensure FastAPI is running.
                  </p>
                </div>
              </div>
              <div className="hidden sm:block text-right">
                <code className="text-[11px] font-mono bg-surface-container px-2 py-1 rounded border border-outline-variant text-on-surface">
                  uvicorn app.main:app --reload --port 8000
                </code>
              </div>
            </div>
          )}

          {/* Real-time Non-Blocking Processing Progress Banner */}
          {activeProcessingStatus && activeProcessingStatus.state === 'Processing' && (
            <div className="bg-surface-container border border-primary/40 rounded p-4 shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4 animate-in fade-in duration-200">
              <div className="flex items-start space-x-3">
                <div className="w-8 h-8 rounded bg-primary-container text-on-primary-container flex items-center justify-center shrink-0">
                  <span className="material-symbols-outlined text-[20px] animate-spin">sync</span>
                </div>
                <div className="space-y-0.5 font-ui">
                  <div className="flex items-center space-x-2">
                    <span className="text-ui-label-sm font-semibold text-primary uppercase font-mono">
                      Background NLP Processing
                    </span>
                    <span className="text-[10px] font-mono text-on-surface-variant">
                      Elapsed: {activeProcessingStatus.elapsed_time_seconds}s
                    </span>
                  </div>
                  <p className="text-ui-label-sm text-on-surface">
                    Stage: <span className="font-semibold text-primary">{activeProcessingStatus.current_stage}</span> ({activeProcessingStatus.progress_percentage}%)
                  </p>
                </div>
              </div>

              <div className="w-full md:w-56 space-y-1 shrink-0">
                <div className="w-full h-1.5 bg-surface-variant rounded-full overflow-hidden">
                  <div
                    className="h-full bg-primary transition-all duration-300"
                    style={{ width: `${activeProcessingStatus.progress_percentage}%` }}
                  />
                </div>
                <p className="text-[10px] text-on-surface-variant text-right font-mono">
                  Non-blocking workspace navigation
                </p>
              </div>
            </div>
          )}

          {/* 1. DASHBOARD OVERVIEW WORKSPACE */}
          {activeTab === 'overview' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              {/* Executive Welcome Banner */}
              <div className="relative rounded bg-surface-container border border-outline-variant p-6 md:p-7 shadow-lg overflow-hidden">
                <div className="relative z-10 flex flex-col md:flex-row md:items-center justify-between gap-5">
                  <div className="space-y-2 max-w-2xl">
                    <div className="flex items-center gap-2">
                      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded text-[10px] font-mono font-bold uppercase tracking-wider bg-primary/10 text-primary border border-primary/20">
                        <span className="material-symbols-outlined text-[14px]">auto_awesome</span>
                        NLP Paper Studio
                      </span>
                      <span className="text-[11px] text-on-surface-variant font-mono hidden sm:inline">
                        PyMuPDF • spaCy v3.7 • TF-IDF • LDA
                      </span>
                    </div>
                    <h2 className="text-headline-lg font-headline font-bold text-on-surface tracking-tight">
                      Executive Research Overview
                    </h2>
                    <p className="text-content-body font-serif text-on-surface-variant text-[15px] leading-relaxed">
                      Rigorous PDF structural extraction, spaCy Named Entity Recognition, mathematical TF-IDF keyword ranking, and unsupervised topic clustering.
                    </p>
                  </div>

                  <div className="flex flex-wrap items-center gap-2 shrink-0">
                    <Button
                      variant="primary"
                      size="md"
                      onClick={() => setActiveTab('upload')}
                      leftIcon={<span className="material-symbols-outlined text-[18px]">upload</span>}
                    >
                      Upload PDFs
                    </Button>
                    <Button
                      variant="secondary"
                      size="md"
                      onClick={() => setActiveTab('comparison')}
                      leftIcon={<span className="material-symbols-outlined text-[18px]">compare_arrows</span>}
                    >
                      Compare
                    </Button>
                    <Button
                      variant="secondary"
                      size="md"
                      onClick={() => setActiveTab('chat')}
                      leftIcon={<span className="material-symbols-outlined text-[18px]">forum</span>}
                    >
                      Assistant
                    </Button>
                  </div>
                </div>
              </div>

              {/* 6 Top Statistics Cards */}
              <TopStatisticsOverview
                paperCount={papers.length}
                totalWords={totalWords}
                topicCount={topicCount}
                similarityScore={similarityScore}
                entityCount={entityCount}
                keywordCount={keywordCount}
              />

              {/* Overview Grid (Active Analysis Preview & Store) */}
              <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
                <div className="lg:col-span-2 space-y-5">
                  {/* Active Analysis Preview Card */}
                  <Card variant="surface" className="space-y-3.5">
                    <CardHeader className="pb-2.5 border-outline-variant">
                      <CardTitle className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center justify-between w-full">
                        <span className="flex items-center gap-2">
                          <span className="material-symbols-outlined text-primary text-[18px]">analytics</span>
                          Active Document Analytics Preview
                        </span>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => setActiveTab('analytics')}
                          rightIcon={<span className="material-symbols-outlined text-[16px]">arrow_forward</span>}
                        >
                          Open Workspace
                        </Button>
                      </CardTitle>
                    </CardHeader>

                    {analysis ? (
                      <div className="space-y-3">
                        <div className="p-3.5 rounded bg-surface-container-low border border-outline-variant/60 space-y-2">
                          <div className="flex items-center justify-between">
                            <h4 className="text-ui-label-md font-headline font-semibold text-on-surface">{analysis.title}</h4>
                            <Badge variant="primary" size="sm">Active Paper</Badge>
                          </div>
                          <p className="text-content-body font-serif text-on-surface-variant text-[14px] line-clamp-2 leading-relaxed">
                            "{analysis.extracted_summary?.summary_text || analysis.summary || 'Summary generated via spaCy NLP engine.'}"
                          </p>
                          <div className="flex items-center space-x-3 text-[11px] text-on-surface-variant font-mono pt-1">
                            <span>{analysis.page_count} Pages</span>
                            <span>•</span>
                            <span>{analysis.word_count.toLocaleString()} Words</span>
                            <span>•</span>
                            <span>{analysis.processing_time_ms} ms</span>
                          </div>
                        </div>

                        {analysis.keywords.length > 0 && (
                          <div className="flex flex-wrap gap-1 pt-1">
                            {analysis.keywords.slice(0, 8).map((k, i) => (
                              <span
                                key={i}
                                className="px-2 py-0.5 rounded text-[11px] font-mono bg-surface-variant text-on-surface border border-outline-variant"
                              >
                                {k.keyword}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="p-8 text-center space-y-2.5 font-ui">
                        <p className="text-ui-label-sm text-on-surface-variant">No active paper loaded in workspace preview.</p>
                        <Button
                          variant="primary"
                          size="sm"
                          onClick={() => setActiveTab('upload')}
                          leftIcon={<span className="material-symbols-outlined text-[16px]">upload</span>}
                        >
                          Upload First PDF
                        </Button>
                      </div>
                    )}
                  </Card>

                  {/* Latest Uploads Store Card */}
                  <Card variant="surface" className="space-y-3.5">
                    <CardHeader className="pb-2.5 border-outline-variant">
                      <CardTitle className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center justify-between w-full">
                        <span className="flex items-center gap-2">
                          <span className="material-symbols-outlined text-secondary text-[18px]">folder_open</span>
                          Latest Uploaded Papers ({papers.length})
                        </span>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => setActiveTab('upload')}
                          rightIcon={<span className="material-symbols-outlined text-[16px]">arrow_forward</span>}
                        >
                          Library View
                        </Button>
                      </CardTitle>
                    </CardHeader>

                    {papers.length > 0 ? (
                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                        {papers.slice(0, 4).map((paper) => (
                          <div
                            key={paper.paper_id}
                            onClick={() => {
                              setActivePaper(paper.paper_id);
                              setActiveTab('analytics');
                            }}
                            className={`p-3 rounded border transition-colors space-y-1.5 cursor-pointer ${
                              activePaperId === paper.paper_id
                                ? 'bg-surface-container-high border-primary'
                                : 'bg-surface-container-low border-outline-variant hover:border-outline'
                            }`}
                          >
                            <h5 className="text-ui-label-sm font-semibold text-on-surface truncate">
                              {paper.title || paper.filename}
                            </h5>
                            <div className="flex items-center justify-between text-[10px] text-on-surface-variant font-mono">
                              <span>{paper.page_count} pages</span>
                              <span>{paper.word_count.toLocaleString()} words</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    ) : (
                      <div className="p-6 text-center text-on-surface-variant font-mono text-xs">
                        No uploaded PDF papers found.
                      </div>
                    )}
                  </Card>
                </div>

                {/* Right Column: Processing Status & System Health */}
                <div className="space-y-5">
                  <Card variant="surface" className="space-y-3">
                    <CardHeader className="pb-2.5 border-outline-variant">
                      <CardTitle className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center gap-2">
                        <span className="material-symbols-outlined text-tertiary text-[18px]">health_and_safety</span>
                        Pipeline Health Status
                      </CardTitle>
                    </CardHeader>
                    <div className="space-y-2 text-xs font-ui">
                      <div className="flex items-center justify-between p-2 rounded bg-surface-container-low border border-outline-variant">
                        <span className="text-on-surface-variant">Backend API</span>
                        <span className="font-mono text-tertiary font-semibold flex items-center gap-1">
                          <span className="w-1.5 h-1.5 rounded-full bg-tertiary"></span>
                          {apiStatus === 'ok' ? 'Connected' : 'Offline'}
                        </span>
                      </div>
                      <div className="flex items-center justify-between p-2 rounded bg-surface-container-low border border-outline-variant">
                        <span className="text-on-surface-variant">spaCy Engine</span>
                        <span className="font-mono text-primary font-semibold">spaCy v3.7</span>
                      </div>
                      <div className="flex items-center justify-between p-2 rounded bg-surface-container-low border border-outline-variant">
                        <span className="text-on-surface-variant">Text Extractor</span>
                        <span className="font-mono text-secondary font-semibold">PyMuPDF</span>
                      </div>
                      <div className="flex items-center justify-between p-2 rounded bg-surface-container-low border border-outline-variant">
                        <span className="text-on-surface-variant">Topic Model</span>
                        <span className="font-mono text-tertiary font-semibold">Gensim LDA</span>
                      </div>
                    </div>
                  </Card>

                  <Card variant="surface" className="space-y-3">
                    <CardHeader className="pb-2.5 border-outline-variant">
                      <CardTitle className="text-ui-label-md font-headline font-semibold text-on-surface flex items-center gap-2">
                        <span className="material-symbols-outlined text-primary text-[18px]">history</span>
                        Recent Activity Log
                      </CardTitle>
                    </CardHeader>
                    <div className="space-y-2 text-xs font-ui">
                      {papers.length > 0 ? (
                        papers.slice(0, 4).map((p, idx) => (
                          <div key={p.paper_id || idx} className="flex items-start space-x-2.5 p-2 rounded bg-surface-container-low border border-outline-variant">
                            <div className="w-1.5 h-1.5 rounded-full bg-primary mt-1.5 shrink-0" />
                            <div className="space-y-0.5 overflow-hidden">
                              <p className="font-semibold text-on-surface truncate">{p.title || p.filename}</p>
                              <p className="text-[10px] text-on-surface-variant font-mono">
                                {p.page_count} pages • {p.word_count.toLocaleString()} words
                              </p>
                            </div>
                          </div>
                        ))
                      ) : (
                        <div className="p-4 text-center text-on-surface-variant font-mono text-[11px]">
                          No activity recorded yet.
                        </div>
                      )}
                    </div>
                  </Card>
                </div>
              </div>
            </div>
          )}

          {/* 2. UPLOAD & LIBRARY WORKSPACE */}
          {activeTab === 'upload' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <div className="space-y-0.5">
                <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-[24px]">folder_open</span>
                  Paper Library &amp; Upload
                </h2>
                <p className="text-ui-label-sm font-ui text-on-surface-variant">
                  Upload PDF research papers, paste raw text content, and organize your collection
                </p>
              </div>

              <Card variant="surface">
                <DropZone onFilesSelected={handleUploadFiles} disabled={isUploading} />
              </Card>

              <div className="space-y-4 pt-2">
                <PaperLibrary onNavigateTab={(tab) => setActiveTab(tab)} />
              </div>
            </div>
          )}

          {/* 3. ANALYTICS WORKSPACE & SUBSECTIONS */}
          {isAnalysisView && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-outline-variant pb-3 gap-3">
                <div>
                  <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2">
                    <span className="material-symbols-outlined text-primary text-[24px]">analytics</span>
                    NLP Analytics Workspace
                  </h2>
                  <p className="text-ui-label-sm font-ui text-on-surface-variant">
                    spaCy NER classification, TF-IDF ranking, POS grammar distribution, architecture, and findings
                  </p>
                </div>

                {papers.length > 1 && activePaperId && (
                  <div className="flex items-center space-x-2 shrink-0">
                    <span className="text-ui-label-sm font-ui text-on-surface-variant">Paper:</span>
                    <select
                      value={activePaperId}
                      onChange={(e) => setActivePaper(e.target.value)}
                      className="bg-surface-container-low border border-outline-variant text-on-surface text-ui-label-sm font-ui rounded px-3 py-1.5 focus:outline-none focus:border-primary cursor-pointer"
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

              {!activePaperId ? (
                <EmptyAnalysis onSelectUpload={() => setActiveTab('upload')} />
              ) : loading ? (
                <LoadingAnalysis status={activeProcessingStatus} />
              ) : error ? (
                <AnalysisError error={error} onRetry={refetch} />
              ) : analysis ? (
                <>
                  {/* Paper Header Card */}
                  <Card variant="surface" className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                    <div>
                      <div className="flex items-center gap-2">
                        <span className="text-[10px] font-mono font-semibold uppercase tracking-wider text-primary bg-primary/10 px-2 py-0.5 rounded border border-primary/20">
                          Active Document
                        </span>
                        <span className="text-[10px] text-on-surface-variant font-mono">
                          {analysis.processing_time_ms} ms pipeline
                        </span>
                      </div>
                      <h3 className="text-headline-sm font-headline font-bold text-on-surface mt-1.5 tracking-tight">
                        {analysis.title}
                      </h3>
                      <p className="text-mono-label font-mono text-[11px] text-on-surface-variant mt-0.5">
                        ID: {analysis.paper_id} • {analysis.page_count} pages •{' '}
                        {analysis.word_count.toLocaleString()} words
                      </p>
                    </div>

                    <div className="flex items-center space-x-2 shrink-0">
                      <Button
                        variant="secondary"
                        size="sm"
                        onClick={() => reanalyzePaper(analysis.paper_id)}
                        leftIcon={<span className="material-symbols-outlined text-[16px]">refresh</span>}
                      >
                        Re-analyze Paper
                      </Button>
                    </div>
                  </Card>

                  {/* Top Stats Overview */}
                  <StatisticsCard
                    statistics={analysis.statistics}
                    pageCount={analysis.page_count}
                    documentStats={analysis.document_stats}
                  />

                  {/* Executive Paper Overview & Research Motive */}
                  {analysis.paper_overview && (
                    <div id="section-overview">
                      <PaperOverviewCard
                        overview={analysis.paper_overview}
                        paperTitle={analysis.title}
                      />
                    </div>
                  )}

                  {/* Section-Aware Extractive Summary Card */}
                  <div id="section-summary">
                    <SummaryCard
                      summary={analysis.summary}
                      paperTitle={analysis.title}
                      extractedSummary={analysis.extracted_summary}
                    />
                  </div>

                  {/* Document Structure Tree View */}
                  <PaperStructureTree
                    structure={analysis.document_structure}
                  />

                  {/* Architecture & Visual PDF Diagrams */}
                  <div id="section-architecture">
                    <ArchitectureTab
                      architectureAnalysis={analysis.architecture_analysis}
                      visualDiagrams={analysis.diagrams}
                    />
                  </div>

                  {/* Key Findings */}
                  <div id="section-findings">
                    <KeyFindingsTab
                      findings={analysis.findings}
                    />
                  </div>

                  {/* Experimental Results & Metrics */}
                  <div id="section-results">
                    <ResultsMetricsTab
                      metrics={analysis.results_and_metrics}
                    />
                  </div>

                  {/* Technical Keywords & Phrases */}
                  <div id="section-keywords">
                    <KeywordBadges keywords={analysis.keywords} />
                  </div>

                  {/* Entities & POS Tag Analytics */}
                  <div id="section-entities">
                    <EntityTable
                      entities={analysis.entities}
                      richEntities={analysis.rich_entities}
                    />
                  </div>

                  <POSTagChart
                    posDistribution={analysis.pos_distribution}
                    topWords={analysis.top_words}
                  />

                  <div id="section-topics">
                    <TopicCard topics={analysis.topics} />
                  </div>

                  <div id="section-methodology">
                    <SectionViewer sections={analysis.sections} />
                  </div>

                  {/* Conclusion & Key Takeaways */}
                  <div id="section-conclusion">
                    <ConclusionTab
                      conclusionAnalysis={analysis.conclusion_analysis}
                    />
                  </div>
                </>
              ) : null}
            </div>
          )}

          {/* 4. COMPARISON WORKSPACE */}
          {activeTab === 'comparison' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <div className="space-y-0.5">
                <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-[24px]">compare_arrows</span>
                  Paper Comparison Workspace
                </h2>
                <p className="text-ui-label-sm font-ui text-on-surface-variant">
                  Evaluate Cosine similarity, Jaccard keyword overlap, spaCy entity overlap, and topic alignment across papers
                </p>
              </div>

              <PaperSelector
                papers={papers}
                selectedPaper1Id={selectedComparisonPapers[0]}
                selectedPaper2Id={selectedComparisonPapers[1]}
                onSelectPaper1={handleSelectPaper1}
                onSelectPaper2={handleSelectPaper2}
                onRunComparison={handleRunComparison}
                isLoading={comparisonLoading}
              />

              {comparisonLoading ? (
                <LoadingComparison />
              ) : comparisonError ? (
                <ComparisonError error={comparisonError} onRetry={handleRunComparison} />
              ) : activeComparison ? (
                <>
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
                </>
              ) : (
                <EmptyComparison
                  paperCount={papers.length}
                  onSelectUpload={() => setActiveTab('upload')}
                />
              )}
            </div>
          )}

          {/* 5. CHARTS WORKSPACE */}
          {activeTab === 'visualization' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-outline-variant pb-3 gap-3">
                <div className="space-y-0.5">
                  <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2">
                    <span className="material-symbols-outlined text-primary text-[24px]">bar_chart</span>
                    Interactive Charts Workspace
                  </h2>
                  <p className="text-ui-label-sm font-ui text-on-surface-variant">
                    Visualization plots for Word Frequency, TF-IDF Keywords, LDA Topic Modeling, and POS Distribution
                  </p>
                </div>

                {papers.length > 1 && activePaperId && (
                  <div className="flex items-center space-x-2 shrink-0">
                    <span className="text-ui-label-sm font-ui text-on-surface-variant">Paper:</span>
                    <select
                      value={activePaperId}
                      onChange={(e) => setActivePaper(e.target.value)}
                      className="bg-surface-container-low border border-outline-variant text-on-surface text-ui-label-sm font-ui rounded px-3 py-1.5 focus:outline-none focus:border-primary cursor-pointer"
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

              {!activePaperId || !analysis ? (
                <Card variant="surface" className="p-10 text-center space-y-3">
                  <span className="material-symbols-outlined text-outline text-[32px]">analytics</span>
                  <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">No Paper Selected for Charts</h3>
                  <p className="text-ui-label-sm font-ui text-on-surface-variant max-w-md mx-auto">
                    Select an uploaded PDF paper to view interactive plots.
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
                      onClick={() => setActiveTab('upload')}
                    >
                      Upload First PDF
                    </Button>
                  )}
                </Card>
              ) : (
                <div className="space-y-5">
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
          )}

          {/* 6. CHAT WORKSPACE */}
          {activeTab === 'chat' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <div className="space-y-0.5">
                <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2">
                  <span className="material-symbols-outlined text-primary text-[24px]">forum</span>
                  NLP Research Assistant
                </h2>
                <p className="text-ui-label-sm font-ui text-on-surface-variant">
                  Interactive assistant for querying paper methodology, spaCy entity extractions, and findings
                </p>
              </div>
              <ChatPanel />
            </div>
          )}

          {/* 7. EXPORT WORKSPACE */}
          {activeTab === 'export' && (
            <div className="space-y-6 animate-in fade-in duration-200">
              <ExportPanel />
            </div>
          )}
        </main>
      </div>
    </div>
  );
};

export default Dashboard;
