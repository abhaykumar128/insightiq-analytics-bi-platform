import React from 'react';
import { Calendar } from 'lucide-react';
import { cn } from '@/utils/cn';

export type DateRangePreset = 'all' | '30d' | '90d' | 'ytd';

export interface DateRangeFilterProps {
  value: DateRangePreset;
  onChange: (val: DateRangePreset) => void;
  className?: string;
}

export const DateRangeFilter: React.FC<DateRangeFilterProps> = ({
  value,
  onChange,
  className,
}) => {
  const options: { id: DateRangePreset; label: string; shortLabel: string }[] = [
    { id: 'all', label: 'All Time', shortLabel: 'All' },
    { id: '30d', label: 'Last 30 Days', shortLabel: '30d' },
    { id: '90d', label: 'Last 90 Days', shortLabel: '90d' },
    { id: 'ytd', label: 'YTD', shortLabel: 'YTD' },
  ];

  return (
    <div
      className={cn(
        'inline-flex items-center gap-1 p-1 rounded-lg border border-slate-200 dark:border-charcoal-700 bg-slate-100/80 dark:bg-charcoal-900/80 text-xs',
        className
      )}
    >
      <div className="pl-1.5 pr-1 text-slate-400">
        <Calendar className="w-3.5 h-3.5" />
      </div>
      {options.map((opt) => (
        <button
          key={opt.id}
          type="button"
          onClick={() => onChange(opt.id)}
          className={cn(
            'px-2 py-1 rounded-md font-medium transition-all duration-150',
            value === opt.id
              ? 'bg-white dark:bg-charcoal-700 text-blue-600 dark:text-blue-400 shadow-sm font-semibold'
              : 'text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-200'
          )}
        >
          <span className="hidden md:inline">{opt.label}</span>
          <span className="md:hidden">{opt.shortLabel}</span>
        </button>
      ))}
    </div>
  );
};
