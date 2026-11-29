/**
 * TypeScript type definitions for Export Engine — Phase 5.
 * Rule TS-01: Zero `any` types.
 */

export type ExportFormat = 'pdf' | 'csv' | 'docx' | 'json';


export interface ExportRequest {
  paper_id: string;
  format: ExportFormat;
  include_comparison?: boolean;
}

export interface ExportOption {
  format: ExportFormat;
  title: string;
  description: string;
  icon: string;
  mimeType: string;
  extension: string;
}
