import React, { useState, useEffect } from 'react';
import Tooltip from '../shared/Tooltip';

export type SidebarTab =
  | 'overview'
  | 'upload'
  | 'analytics'
  | 'comparison'
  | 'visualization'
  | 'chat'
  | 'export'
  // Analysis sub-views
  | 'summary'
  | 'keywords'
  | 'entities'
  | 'topics'
  | 'methodology'
  | 'architecture'
  | 'findings'
  | 'results'
  | 'conclusion';

export interface SidebarProps {
  activeTab?: SidebarTab | string;
  onSelectTab?: (tab: SidebarTab) => void;
  paperCount?: number;
  isOpenMobile?: boolean;
  onCloseMobile?: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  activeTab = 'overview',
  onSelectTab,
  paperCount = 0,
  isOpenMobile = false,
  onCloseMobile,
}) => {
  // Collapsed state persisted in localStorage
  const [isCollapsed, setIsCollapsed] = useState<boolean>(() => {
    const saved = localStorage.getItem('rm_sidebar_collapsed');
    return saved ? JSON.parse(saved) : false;
  });

  useEffect(() => {
    localStorage.setItem('rm_sidebar_collapsed', JSON.stringify(isCollapsed));
  }, [isCollapsed]);

  const handleTabClick = (tabId: SidebarTab) => {
    if (onSelectTab) {
      onSelectTab(tabId);
    }
    if (onCloseMobile) {
      onCloseMobile();
    }
  };

  // Main Research Navigation
  const researchItems: { id: SidebarTab; label: string; icon: string }[] = [
    { id: 'overview', label: 'Dashboard', icon: 'dashboard' },
    { id: 'upload', label: 'Papers', icon: 'description' },
    { id: 'comparison', label: 'Compare', icon: 'compare_arrows' },
    { id: 'export', label: 'Reports', icon: 'assessment' },
    { id: 'visualization', label: 'Charts', icon: 'bar_chart' },
  ];

  // Analysis Detailed Subsections
  const analysisItems: { id: SidebarTab; label: string; icon: string }[] = [
    { id: 'analytics', label: 'Overview', icon: 'visibility' },
    { id: 'summary', label: 'Summary', icon: 'summarize' },
    { id: 'keywords', label: 'Keywords', icon: 'key' },
    { id: 'entities', label: 'Entities', icon: 'category' },
    { id: 'topics', label: 'Topics', icon: 'topic' },
    { id: 'methodology', label: 'Methodology', icon: 'psychology' },
    { id: 'architecture', label: 'Architecture', icon: 'architecture' },
    { id: 'findings', label: 'Findings', icon: 'insights' },
    { id: 'results', label: 'Results', icon: 'analytics' },
    { id: 'conclusion', label: 'Conclusion', icon: 'fact_check' },
  ];

  const assistantItems: { id: SidebarTab; label: string; icon: string }[] = [
    { id: 'chat', label: 'Research Chat', icon: 'forum' },
  ];

  const renderNavButton = (item: { id: SidebarTab; label: string; icon: string }, isSubItem = false) => {
    const active = activeTab === item.id;

    const buttonContent = (
      <button
        key={item.id}
        role="tab"
        aria-selected={active}
        onClick={() => handleTabClick(item.id)}
        className={`w-full py-2 flex items-center ${
          isCollapsed ? 'justify-center px-0' : isSubItem ? 'justify-between pl-6 pr-3' : 'justify-between px-3'
        } rounded text-ui-label-md font-ui transition-colors duration-150 cursor-pointer ${
          active
            ? 'text-primary font-bold border-l-2 border-primary bg-primary/15 pl-2.5'
            : 'text-on-surface-variant hover:bg-primary/8 hover:text-on-surface'
        }`}
      >
        <div className={`flex items-center ${isCollapsed ? 'justify-center' : 'gap-3'} truncate`}>
          <span
            className={`material-symbols-outlined text-[20px] shrink-0 ${active ? 'text-primary' : 'text-on-surface-variant'}`}
            style={active ? { fontVariationSettings: "'FILL' 1" } : undefined}
          >
            {item.icon}
          </span>
          {!isCollapsed && <span className="truncate">{item.label}</span>}
        </div>
        {!isCollapsed && item.id === 'upload' && paperCount > 0 && (
          <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-surface-container-high border border-outline-variant text-primary font-medium shrink-0">
            {paperCount}
          </span>
        )}
      </button>
    );

    return isCollapsed ? (
      <Tooltip key={item.id} content={item.label} position="right" className="relative flex flex-col w-full">
        {buttonContent}
      </Tooltip>
    ) : (
      buttonContent
    );
  };

  return (
    <>
      {/* Mobile Backdrop Overlay */}
      {isOpenMobile && (
        <div
          onClick={onCloseMobile}
          className="fixed inset-0 top-16 z-30 bg-background/80 backdrop-blur-sm lg:hidden"
        />
      )}

      {/* Sidebar Drawer Container */}
      <aside
        className={`fixed lg:sticky top-16 lg:top-0 left-0 z-40 h-[calc(100vh-4rem)] lg:h-full bg-surface border-r border-outline-variant py-4 px-3 flex flex-col justify-start transition-all duration-200 ease-in-out shrink-0 select-none overflow-y-auto overflow-x-hidden ${
          isCollapsed ? 'lg:w-[72px]' : 'lg:w-[320px]'
        } ${isOpenMobile ? 'w-[320px] translate-x-0 shadow-2xl' : '-translate-x-full lg:translate-x-0'}`}
        aria-label="Sidebar Navigation"
      >
        {/* Brand Header */}
        <div
          className={`flex items-center pb-4 mb-2 border-b border-outline-variant shrink-0 w-full ${
            isCollapsed ? 'justify-center' : 'justify-between px-2'
          }`}
        >
          {!isCollapsed ? (
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 bg-primary-container border border-primary/30 rounded flex items-center justify-center shrink-0">
                <span className="material-symbols-outlined text-primary text-[22px]" style={{ fontVariationSettings: "'FILL' 1" }}>
                  neurology
                </span>
              </div>
              <div>
                <h1 className="font-headline text-headline-sm font-bold text-primary tracking-tight leading-none">
                  ResearchMind
                </h1>
                <p className="font-ui text-ui-label-sm text-on-surface-variant mt-0.5">
                  NLP Paper Analysis
                </p>
              </div>
            </div>
          ) : (
            <div className="w-9 h-9 bg-primary-container border border-primary/30 rounded flex items-center justify-center shrink-0">
              <span className="material-symbols-outlined text-primary text-[22px]" style={{ fontVariationSettings: "'FILL' 1" }}>
                neurology
              </span>
            </div>
          )}

          <button
            onClick={() => setIsCollapsed(!isCollapsed)}
            className="hidden lg:flex p-1.5 rounded hover:bg-surface-container text-on-surface-variant hover:text-on-surface transition-colors cursor-pointer"
            aria-label={isCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            title={isCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
          >
            <span className="material-symbols-outlined text-[18px]">
              {isCollapsed ? 'chevron_right' : 'chevron_left'}
            </span>
          </button>
        </div>

        {/* Navigation Sections */}
        <div className="flex flex-col gap-1 flex-1 overflow-y-auto pr-1">
          {/* 1. RESEARCH SECTION */}
          {!isCollapsed && (
            <div className="px-3 pt-2 pb-1 text-[11px] font-mono uppercase tracking-wider text-outline font-semibold">
              Research
            </div>
          )}
          {researchItems.map((item) => renderNavButton(item))}

          {/* Section Divider */}
          <div className="my-2 border-t border-outline-variant opacity-60" />

          {/* 2. ANALYSIS SECTION */}
          {!isCollapsed && (
            <div className="px-3 pt-1 pb-1 text-[11px] font-mono uppercase tracking-wider text-outline font-semibold">
              Analysis
            </div>
          )}
          {analysisItems.map((item) => renderNavButton(item, true))}

          {/* Section Divider */}
          <div className="my-2 border-t border-outline-variant opacity-60" />

          {/* 3. ASSISTANT SECTION */}
          {!isCollapsed && (
            <div className="px-3 pt-1 pb-1 text-[11px] font-mono uppercase tracking-wider text-outline font-semibold">
              Assistant
            </div>
          )}
          {assistantItems.map((item) => renderNavButton(item))}
        </div>
      </aside>
    </>
  );
};

export default Sidebar;
