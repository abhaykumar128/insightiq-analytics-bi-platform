import React from 'react';
import { LoadingSkeleton } from '@/components/ui/LoadingSkeleton';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { cn } from '@/utils/cn';

export interface ChartCardProps {
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
  isLoading?: boolean;
  isError?: boolean;
  isEmpty?: boolean;
  onRetry?: () => void;
  children: React.ReactNode;
  className?: string;
  heightClass?: string;
}

export const ChartCard: React.FC<ChartCardProps> = ({
  title,
  subtitle,
  action,
  isLoading = false,
  isError = false,
  isEmpty = false,
  onRetry,
  children,
  className,
  heightClass = 'h-72',
}) => {
  return (
    <div
      className={cn(
        'p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900/90 shadow-sm flex flex-col justify-between transition-all duration-200',
        'hover:border-slate-300 dark:hover:border-charcoal-700 hover:shadow-md',
        className
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between gap-2 mb-4 shrink-0">
        <div>
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100 tracking-tight">
            {title}
          </h3>
          {subtitle && (
            <p className="text-2xs text-slate-500 dark:text-slate-400 mt-0.5">
              {subtitle}
            </p>
          )}
        </div>
        {action && <div className="shrink-0">{action}</div>}
      </div>

      {/* Body Canvas */}
      <div className={cn('w-full relative flex items-center justify-center', heightClass)}>
        {isLoading ? (
          <div className="w-full h-full flex flex-col justify-center space-y-3 p-4">
            <LoadingSkeleton variant="text" className="h-4 w-1/3" />
            <LoadingSkeleton variant="card" className="h-44 w-full" />
          </div>
        ) : isError ? (
          <ErrorState onRetry={onRetry} />
        ) : isEmpty ? (
          <EmptyState title="No chart data available" description="Try selecting a different date range or filter." />
        ) : (
          children
        )}
      </div>
    </div>
  );
};
