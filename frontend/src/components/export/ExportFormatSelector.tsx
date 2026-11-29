import React from 'react';
import { ExportFormat, ExportOption } from '../../types/Export';

interface ExportFormatSelectorProps {
  selectedFormat: ExportFormat;
  onSelectFormat: (format: ExportFormat) => void;
}

export const EXPORT_OPTIONS: ExportOption[] = [
  {
    format: 'pdf',
    title: 'PDF Document Report',
    description: 'Formatted scholarly report with Executive Summary, Keywords, NER, Topics, and Statistics tables.',
    icon: 'picture_as_pdf',
    mimeType: 'application/pdf',
    extension: '.pdf',
  },
  {
    format: 'csv',
    title: 'CSV Data Export',
    description: 'Structured UTF-8 raw data rows for keywords, entities, topic weights, and POS statistics.',
    icon: 'table_view',
    mimeType: 'text/csv',
    extension: '.csv',
  },
  {
    format: 'docx',
    title: 'Word Document (.docx)',
    description: 'Editable Word document containing formatted headings, tables, and summaries.',
    icon: 'description',
    mimeType: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    extension: '.docx',
  },
  {
    format: 'json',
    title: 'Complete Structured JSON',
    description: '100% complete nested JSON payload containing all metadata, statistics, keywords, entities, and topics.',
    icon: 'code',
    mimeType: 'application/json',
    extension: '.json',
  },
];

export const ExportFormatSelector: React.FC<ExportFormatSelectorProps> = ({
  selectedFormat,
  onSelectFormat,
}) => {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {EXPORT_OPTIONS.map((opt) => {
        const isSelected = selectedFormat === opt.format;
        return (
          <div
            key={opt.format}
            onClick={() => onSelectFormat(opt.format)}
            className={`p-4 rounded border cursor-pointer transition-colors space-y-2.5 ${
              isSelected
                ? 'bg-surface-container-high border-primary'
                : 'bg-surface-container-low border-outline-variant hover:border-outline'
            }`}
          >
            <div className="flex items-center justify-between">
              <span className={`material-symbols-outlined text-[24px] ${isSelected ? 'text-primary' : 'text-on-surface-variant'}`}>
                {opt.icon}
              </span>
              <span
                className={`w-3.5 h-3.5 rounded-full border flex items-center justify-center ${
                  isSelected
                    ? 'border-primary bg-primary'
                    : 'border-outline-variant'
                }`}
              >
                {isSelected && <span className="w-1.5 h-1.5 rounded-full bg-on-primary" />}
              </span>
            </div>

            <div>
              <h4 className="text-ui-label-sm font-headline font-semibold text-on-surface">{opt.title}</h4>
              <p className="text-[11px] font-ui text-on-surface-variant mt-0.5 leading-relaxed">
                {opt.description}
              </p>
            </div>

            <div className="pt-2 flex items-center justify-between border-t border-outline-variant/60 text-[10px] font-mono text-on-surface-variant">
              <span>{opt.extension}</span>
              <span className="uppercase">{opt.format}</span>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default ExportFormatSelector;
