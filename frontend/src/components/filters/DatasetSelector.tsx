import React, { useState, useRef, useEffect } from 'react';
import { Database, ChevronDown, Check, FileSpreadsheet, FileText } from 'lucide-react';
import { cn } from '@/utils/cn';
import { useWorkspace } from '@/context/WorkspaceContext';

export interface DatasetSelectorProps {
  value?: string;
  onChange?: (val: string) => void;
  className?: string;
}

export const DatasetSelector: React.FC<DatasetSelectorProps> = ({
  className,
}) => {
  const { workspaceDatasets, activeDatasetId, selectActiveDataset } = useWorkspace();
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const options = [
    ...workspaceDatasets.map((ds) => ({
      id: ds.dataset_id,
      name: ds.dataset_name,
      sub: `${ds.file_format} • ${ds.row_count.toLocaleString()} rows${ds.is_sample ? ' • Sample' : ''}`,
      isDoc: ds.file_classification === 'unstructured_text',
    })),
    {
      id: 'olist-brazil',
      name: 'Olist Reference Warehouse',
      sub: 'Built-in E-Commerce (2016–18)',
      isDoc: false,
    },
  ];

  const selected = options.find((d) => d.id === activeDatasetId) || options[0];

  return (
    <div ref={dropdownRef} className={cn('relative', className)}>
      <button
        type="button"
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-1.5 rounded-lg border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 hover:bg-slate-50 dark:hover:bg-charcoal-800 text-xs font-medium text-slate-700 dark:text-slate-200 shadow-sm transition-colors"
        title="Active workspace dataset"
      >
        <Database className="w-3.5 h-3.5 text-blue-500 shrink-0" />
        <span className="truncate max-w-[155px] font-semibold">{selected?.name}</span>
        <ChevronDown className={cn('w-3.5 h-3.5 text-slate-400 transition-transform duration-150', isOpen && 'rotate-180')} />
      </button>

      {isOpen && (
        <div className="absolute right-0 mt-1.5 w-72 rounded-xl border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 shadow-xl py-1.5 z-50">
          <div className="px-3 py-1.5 border-b border-slate-100 dark:border-charcoal-800">
            <span className="text-2xs font-bold uppercase tracking-wider text-slate-400">
              Active Workspace Dataset ({options.length})
            </span>
          </div>
          <div className="py-1 max-h-72 overflow-y-auto">
            {options.map((ds) => {
              const isSelected = ds.id === activeDatasetId;
              return (
                <button
                  key={ds.id}
                  type="button"
                  onClick={() => {
                    selectActiveDataset(ds.id);
                    setIsOpen(false);
                  }}
                  className={cn(
                    'w-full flex items-center justify-between px-3 py-2 text-left text-xs transition-colors',
                    isSelected
                      ? 'bg-blue-50 dark:bg-blue-950/30 text-blue-600 dark:text-blue-400'
                      : 'text-slate-700 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-charcoal-800'
                  )}
                >
                  <div className="flex items-center gap-2 min-w-0">
                    {ds.isDoc ? (
                      <FileText className="w-3.5 h-3.5 shrink-0 text-amber-500" />
                    ) : (
                      <FileSpreadsheet className="w-3.5 h-3.5 shrink-0 text-slate-400" />
                    )}
                    <div className="truncate">
                      <p className="font-semibold truncate">{ds.name}</p>
                      <p className="text-2xs text-slate-400 truncate">{ds.sub}</p>
                    </div>
                  </div>
                  {isSelected && <Check className="w-3.5 h-3.5 text-blue-500 shrink-0" />}
                </button>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};
