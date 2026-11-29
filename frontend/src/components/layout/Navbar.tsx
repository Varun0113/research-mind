import React, { useState } from 'react';
import Badge from '../shared/Badge';
import ThemeToggle from '../shared/ThemeToggle';
import { SidebarTab } from './Sidebar';
import { usePapers } from '../../store/PapersContext';
import { downloadOriginalPdf } from '../../services/api';

export interface NavbarProps {
  apiStatus: string;
  activeTab?: SidebarTab | string;
  onSelectTab?: (tab: SidebarTab) => void;
  onToggleSidebar?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  apiStatus,
  activeTab = 'overview',
  onSelectTab,
  onToggleSidebar,
}) => {
  const isConnected = apiStatus === 'ok' || apiStatus === 'connected';
  const { papers, activePaperId, activeAnalysis } = usePapers();
  const [searchQuery, setSearchQuery] = useState('');
  const [isDownloadingPdf, setIsDownloadingPdf] = useState(false);

  const activePaper = papers.find((p) => p.paper_id === activePaperId);
  const activeTitle = activeAnalysis?.title || activePaper?.title || activePaper?.filename;

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim() && onSelectTab) {
      onSelectTab('analytics');
    }
  };

  const handleDownloadPdf = async () => {
    if (!activePaperId) return;
    try {
      setIsDownloadingPdf(true);
      const filename = activePaper?.filename || `${activeTitle || 'document'}.pdf`;
      await downloadOriginalPdf(activePaperId, filename);
    } catch {
      // Handled silently or via state
    } finally {
      setIsDownloadingPdf(false);
    }
  };

  return (
    <header className="fixed top-0 left-0 right-0 z-50 w-full bg-surface/95 backdrop-blur-md border-b border-outline-variant px-4 lg:px-6 h-16 flex items-center justify-between shadow-sm gap-4">
      {/* Left: Brand / Active Paper Context */}
      <div className="flex items-center gap-3 min-w-0">
        {onToggleSidebar && (
          <button
            onClick={onToggleSidebar}
            className="lg:hidden p-1.5 text-on-surface-variant hover:text-on-surface hover:bg-surface-container rounded transition-colors cursor-pointer"
            aria-label="Toggle Navigation Menu"
          >
            <span className="material-symbols-outlined text-[22px]">menu</span>
          </button>
        )}

        <div
          onClick={() => onSelectTab && onSelectTab('overview')}
          className="flex items-center gap-2.5 cursor-pointer group shrink-0"
        >
          <span className="font-headline font-bold text-headline-sm text-primary">ResearchMind</span>
          <span className="text-outline-variant hidden sm:inline">|</span>
        </div>

        {/* Current Paper Pill */}
        {activeTitle ? (
          <div className="hidden sm:flex items-center gap-1.5 text-on-surface text-ui-label-md font-ui truncate max-w-[280px] lg:max-w-[380px]" title={activeTitle}>
            <span className="material-symbols-outlined text-outline text-[16px] shrink-0">article</span>
            <span className="truncate text-on-surface">{activeTitle}</span>
          </div>
        ) : (
          <div className="hidden sm:flex items-center gap-1.5 text-on-surface-variant text-ui-label-sm font-ui">
            <span className="material-symbols-outlined text-outline text-[16px]">neurology</span>
            <span>NLP Analysis Studio</span>
          </div>
        )}
      </div>

      {/* Center: Search Field */}
      <div className="hidden md:flex flex-1 max-w-sm mx-2">
        <form onSubmit={handleSearchSubmit} className="w-full relative">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search entities, terms, sections..."
            className="w-full bg-surface-container-low border border-outline-variant text-on-surface placeholder:text-outline text-ui-label-sm font-ui rounded-xl pl-8 pr-3 py-1.5 focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-colors"
          />
          <span className="material-symbols-outlined text-outline text-[16px] absolute left-2.5 top-2 pointer-events-none">
            search
          </span>
        </form>
      </div>

      {/* Right: Actions, Theme & Status */}
      <div className="flex items-center gap-2.5 shrink-0">
        {/* Context Quick Links */}
        <nav className="hidden xl:flex items-center gap-4 h-full border-r border-outline-variant pr-4">
          <button
            onClick={() => onSelectTab && onSelectTab('overview')}
            className={`text-ui-label-sm font-ui transition-colors cursor-pointer ${
              activeTab === 'overview' ? 'text-primary font-semibold' : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Overview
          </button>
          <button
            onClick={() => onSelectTab && onSelectTab('summary')}
            className={`text-ui-label-sm font-ui transition-colors cursor-pointer ${
              activeTab === 'summary' ? 'text-primary font-semibold' : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Summary
          </button>
          <button
            onClick={() => onSelectTab && onSelectTab('methodology')}
            className={`text-ui-label-sm font-ui transition-colors cursor-pointer ${
              activeTab === 'methodology' ? 'text-primary font-semibold' : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Methodology
          </button>
          <button
            onClick={() => onSelectTab && onSelectTab('results')}
            className={`text-ui-label-sm font-ui transition-colors cursor-pointer ${
              activeTab === 'results' ? 'text-primary font-semibold' : 'text-on-surface-variant hover:text-on-surface'
            }`}
          >
            Results
          </button>
        </nav>



        {/* Original PDF Download Button */}
        {activePaperId && (
          <button
            onClick={handleDownloadPdf}
            disabled={isDownloadingPdf}
            className="p-1.5 text-on-surface-variant hover:text-primary hover:bg-surface-container rounded transition-colors cursor-pointer"
            title="Download Original PDF"
            aria-label="Download Original PDF"
          >
            <span className="material-symbols-outlined text-[18px]">picture_as_pdf</span>
          </button>
        )}

        {/* Compare Shortcut */}
        <button
          onClick={() => onSelectTab && onSelectTab('comparison')}
          className="p-1.5 text-on-surface-variant hover:text-primary hover:bg-surface-container rounded transition-colors cursor-pointer"
          title="Compare Papers"
          aria-label="Compare Papers"
        >
          <span className="material-symbols-outlined text-[18px]">compare_arrows</span>
        </button>

        {/* Theme Switcher (Dark / Light) */}
        <ThemeToggle />

        {/* API Health Status Badge */}
        <Badge
          variant={isConnected ? 'success' : 'danger'}
          pulse={true}
          size="sm"
          className="font-mono text-[11px]"
        >
          <span className="hidden sm:inline">{isConnected ? 'API Online' : 'API Offline'}</span>
          <span className="sm:hidden">{isConnected ? 'Online' : 'Offline'}</span>
        </Badge>
      </div>
    </header>
  );
};

export default Navbar;
