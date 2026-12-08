import React from 'react';
import { cn } from '@/utils/cn';

export interface LoadingSkeletonProps extends React.HTMLAttributes<HTMLDivElement> {
  variant?: 'text' | 'card' | 'circle' | 'table';
  rows?: number;
}

export const LoadingSkeleton: React.FC<LoadingSkeletonProps> = ({
  variant = 'text',
  rows = 4,
  className,
  ...props
}) => {
  const base = 'animate-pulse bg-slate-200 dark:bg-charcoal-700/60 rounded';

  if (variant === 'circle') {
    return <div className={cn(base, 'rounded-full w-10 h-10', className)} {...props} />;
  }

  if (variant === 'card') {
    return (
      <div
        className={cn('p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 space-y-4', className)}
        {...props}
      >
        <div className={cn(base, 'h-4 w-1/3')} />
        <div className={cn(base, 'h-8 w-1/2')} />
        <div className={cn(base, 'h-4 w-2/3')} />
      </div>
    );
  }

  if (variant === 'table') {
    return (
      <div className={cn('w-full space-y-2', className)} {...props}>
        <div className={cn(base, 'h-9 w-full rounded-md mb-4 bg-slate-300 dark:bg-charcoal-600')} />
        {Array.from({ length: rows }).map((_, i) => (
          <div key={i} className="flex gap-4 items-center py-2">
            <div className={cn(base, 'h-4 w-1/4')} />
            <div className={cn(base, 'h-4 w-1/3')} />
            <div className={cn(base, 'h-4 w-1/4')} />
            <div className={cn(base, 'h-4 w-1/6')} />
          </div>
        ))}
      </div>
    );
  }

  return <div className={cn(base, 'h-4 w-full', className)} {...props} />;
};
