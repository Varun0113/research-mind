import React from 'react';
import { ExportFormat } from '../../types/Export';

interface ExportButtonProps {
  format: ExportFormat;
  onClick: () => void;
  isLoading: boolean;
  stageText?: string | null;
  disabled?: boolean;
}

export const ExportButton: React.FC<ExportButtonProps> = ({
  format,
  onClick,
  isLoading,
  stageText,
  disabled = false,
}) => {
  const getFormatLabel = () => {
    switch (format) {
      case 'pdf':
        return 'Download PDF Report';
      case 'csv':
        return 'Export CSV Data';
      case 'docx':
        return 'Download DOCX File';
      case 'json':
        return 'Download Complete JSON';
      default:
        return 'Download Export';
    }
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled || isLoading}
      className="py-2.5 px-6 bg-primary hover:bg-primary-hover active:bg-primary-active disabled:opacity-50 text-on-primary font-semibold text-ui-label-sm font-ui rounded transition-colors flex items-center justify-center space-x-2 cursor-pointer shadow-sm"
    >
      {isLoading ? (
        <>
          <span className="w-4 h-4 border-2 border-on-primary border-t-transparent rounded-full animate-spin" />
          <span>{stageText || 'Generating Report...'}</span>
        </>
      ) : (
        <>
          <span className="material-symbols-outlined text-[18px]">download</span>
          <span>{getFormatLabel()}</span>
        </>
      )}
    </button>
  );
};

export default ExportButton;
