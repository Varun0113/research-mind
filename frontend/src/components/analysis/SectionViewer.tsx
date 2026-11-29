import React, { useState } from 'react';

interface SectionViewerProps {
  sections: Record<string, string>;
}

export const SectionViewer: React.FC<SectionViewerProps> = ({ sections }) => {
  const sectionKeys = Object.keys(sections);
  const activeKeys = sectionKeys.filter((k) => sections[k] && sections[k].trim().length > 0);
  const [activeTab, setActiveTab] = useState<string>(activeKeys[0] || 'Abstract');

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      <div className="flex items-center space-x-3 border-b border-outline-variant pb-3">
        <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
          <span className="material-symbols-outlined text-[20px]">auto_stories</span>
        </div>
        <div>
          <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">
            Detected Document Sections
          </h3>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Academic structure detected via section headings
          </p>
        </div>
      </div>

      {/* Section Tabs */}
      <div className="flex flex-wrap gap-1.5 border-b border-outline-variant pb-3">
        {sectionKeys.map((secName) => {
          const hasContent = sections[secName] && sections[secName].trim().length > 0;
          const isActive = activeTab === secName;

          return (
            <button
              key={secName}
              onClick={() => setActiveTab(secName)}
              className={`px-3 py-1 rounded text-ui-label-sm font-ui transition-colors cursor-pointer ${
                isActive
                  ? 'bg-surface-container-high text-primary font-semibold border border-primary/40'
                  : hasContent
                  ? 'bg-surface-container-low text-on-surface-variant hover:text-on-surface border border-transparent'
                  : 'bg-surface-container-low text-outline opacity-50 cursor-not-allowed'
              }`}
            >
              {secName}
              {hasContent && (
                <span className="ml-1.5 inline-block w-1.5 h-1.5 rounded-full bg-primary" />
              )}
            </button>
          );
        })}
      </div>

      {/* Active Section Content */}
      <div className="bg-surface-container-low border border-outline-variant rounded p-4 max-h-64 overflow-y-auto font-serif text-content-body text-on-surface text-[14px] leading-relaxed whitespace-pre-wrap">
        {sections[activeTab] && sections[activeTab].trim().length > 0 ? (
          sections[activeTab]
        ) : (
          <span className="text-on-surface-variant italic font-ui text-ui-label-sm">
            Section heading '{activeTab}' was not explicitly detected in this paper.
          </span>
        )}
      </div>
    </div>
  );
};

export default SectionViewer;
