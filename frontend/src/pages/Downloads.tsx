import React from 'react';
import PageWrapper from '../components/layout/PageWrapper';
import ExportPanel from '../components/export/ExportPanel';

export const DownloadsPage: React.FC = () => {
  return (
    <PageWrapper>
      <div className="space-y-6">
        {/* Header Title */}
        <div className="space-y-1 border-b border-outline-variant pb-3">
          <h2 className="text-headline-md font-headline font-semibold text-on-surface flex items-center gap-2.5">
            <span className="material-symbols-outlined text-primary text-[24px]">assessment</span>
            Export Reports Workspace
          </h2>
          <p className="text-ui-label-sm font-ui text-on-surface-variant">
            Generate and download formatted PDF, DOCX, CSV, or JSON analysis reports for active research papers.
          </p>
        </div>

        {/* Export Panel Workspace */}
        <ExportPanel />
      </div>
    </PageWrapper>
  );
};

export default DownloadsPage;
