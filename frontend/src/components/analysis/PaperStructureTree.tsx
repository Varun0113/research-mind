import React, { useState } from 'react';
import { SectionNode } from '../../types/Analysis';

interface PaperStructureTreeProps {
  structure?: SectionNode[];
}

export const PaperStructureTree: React.FC<PaperStructureTreeProps> = ({ structure }) => {
  const [selectedNode, setSelectedNode] = useState<SectionNode | null>(
    structure && structure.length > 0 ? structure[0] : null
  );

  const nodes = structure ?? [];

  return (
    <div className="bg-surface-container border border-outline-variant rounded p-5 space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between border-b border-outline-variant pb-3 gap-3">
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded bg-primary-container border border-primary/30 flex items-center justify-center text-primary shrink-0">
            <span className="material-symbols-outlined text-[20px]">account_tree</span>
          </div>
          <div>
            <h3 className="text-ui-label-lg font-headline font-semibold text-on-surface">Paper Document Structure</h3>
            <p className="text-ui-label-sm font-ui text-on-surface-variant">
              Structural outline and section hierarchy
            </p>
          </div>
        </div>
        <span className="px-2.5 py-0.5 text-[11px] font-mono font-semibold bg-primary/10 text-primary border border-primary/20 rounded">
          {nodes.length} main section{nodes.length !== 1 ? 's' : ''}
        </span>
      </div>

      {/* Content Layout */}
      <div>
        {nodes.length === 0 ? (
          <div className="py-10 text-center text-on-surface-variant text-ui-label-sm">
            No explicit document structure headings detected.
          </div>
        ) : (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
            {/* Tree Navigation */}
            <div className="lg:col-span-5 space-y-2 border-r border-outline-variant pr-4">
              <h4 className="text-ui-label-sm font-mono font-semibold uppercase tracking-wider text-on-surface-variant mb-2">
                Document Sections
              </h4>
              <div className="space-y-1 max-h-[380px] overflow-y-auto pr-1">
                {nodes.map((node) => {
                  const isSelected = selectedNode?.section_id === node.section_id;
                  return (
                    <div key={node.section_id} className="space-y-1">
                      <button
                        onClick={() => setSelectedNode(node)}
                        className={`w-full text-left px-3 py-1.5 rounded text-ui-label-sm font-ui flex items-center justify-between transition-colors cursor-pointer ${
                          isSelected
                            ? 'bg-surface-container-high text-primary font-semibold border border-primary/40'
                            : 'bg-surface-container-low text-on-surface hover:bg-surface-container border border-transparent'
                        }`}
                      >
                        <div className="flex items-center space-x-2 truncate">
                          <span className="w-1.5 h-1.5 rounded-full bg-primary shrink-0" />
                          <span className="truncate">{node.title}</span>
                        </div>
                        <div className="flex items-center space-x-1.5 shrink-0 text-[10px] font-mono text-on-surface-variant">
                          <span>P.{node.page_number}</span>
                          <span>•</span>
                          <span>{node.word_count}w</span>
                        </div>
                      </button>

                      {/* Children Subsections */}
                      {node.children && node.children.length > 0 && (
                        <div className="pl-3.5 space-y-0.5">
                          {node.children.map((child) => {
                            const isChildSelected = selectedNode?.section_id === child.section_id;
                            return (
                              <button
                                key={child.section_id}
                                onClick={() => setSelectedNode(child)}
                                className={`w-full text-left px-2.5 py-1 rounded text-[11px] font-ui flex items-center justify-between transition-colors cursor-pointer ${
                                  isChildSelected
                                    ? 'bg-primary/10 text-primary border border-primary/20'
                                    : 'text-on-surface-variant hover:text-on-surface hover:bg-surface-container'
                                }`}
                              >
                                <span className="truncate">↳ {child.title}</span>
                                <span className="text-[9px] font-mono text-on-surface-variant">
                                  P.{child.page_number}
                                </span>
                              </button>
                            );
                          })}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Content Preview */}
            <div className="lg:col-span-7 space-y-3">
              {selectedNode ? (
                <div className="bg-surface-container-low border border-outline-variant rounded p-4 space-y-3">
                  <div className="flex items-center justify-between border-b border-outline-variant pb-2.5">
                    <div>
                      <span className="inline-block px-2 py-0.5 rounded text-[10px] font-mono font-semibold uppercase tracking-wider bg-primary/10 text-primary border border-primary/20 mb-1">
                        {selectedNode.section_category}
                      </span>
                      <h4 className="text-ui-label-md font-headline font-semibold text-on-surface">
                        {selectedNode.title}
                      </h4>
                    </div>
                    <div className="text-right text-[10px] text-on-surface-variant font-mono">
                      <div>Page {selectedNode.page_number}</div>
                      <div>{selectedNode.word_count} words</div>
                    </div>
                  </div>

                  <div>
                    <h5 className="text-[10px] font-mono font-semibold uppercase tracking-wider text-on-surface-variant mb-1.5">
                      Section Content Excerpt
                    </h5>
                    <p className="font-serif text-content-body text-on-surface text-[14px] leading-relaxed bg-surface p-3.5 rounded border border-outline-variant/60">
                      {selectedNode.content_excerpt || 'No text content excerpt available.'}
                    </p>
                  </div>
                </div>
              ) : (
                <div className="flex items-center justify-center h-full text-on-surface-variant text-ui-label-sm">
                  Select a section on the left to preview content.
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default PaperStructureTree;
