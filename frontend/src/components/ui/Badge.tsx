import React from 'react';
import { cn } from '@/utils/cn';

export type BadgeVariant = 'default' | 'success' | 'warning' | 'error' | 'info' | 'violet';
export type BadgeSize = 'sm' | 'md';

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  size?: BadgeSize;
  dot?: boolean;
}

export const Badge: React.FC<BadgeProps> = ({
  className,
  children,
  variant = 'default',
  size = 'md',
  dot = false,
  ...props
}) => {
  const variants: Record<BadgeVariant, { bg: string; dotColor: string }> = {
    default: {
      bg: 'bg-slate-100 text-slate-700 dark:bg-charcoal-800 dark:text-slate-300 border-slate-200 dark:border-charcoal-700',
      dotColor: 'bg-slate-400',
    },
    success: {
      bg: 'bg-emerald-50 text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800/50',
      dotColor: 'bg-emerald-500',
    },
    warning: {
      bg: 'bg-amber-50 text-amber-700 dark:bg-amber-950/40 dark:text-amber-300 border-amber-200 dark:border-amber-800/50',
      dotColor: 'bg-amber-500',
    },
    error: {
      bg: 'bg-rose-50 text-rose-700 dark:bg-rose-950/40 dark:text-rose-300 border-rose-200 dark:border-rose-800/50',
      dotColor: 'bg-rose-500',
    },
    info: {
      bg: 'bg-blue-50 text-blue-700 dark:bg-blue-950/40 dark:text-blue-300 border-blue-200 dark:border-blue-800/50',
      dotColor: 'bg-blue-500',
    },
    violet: {
      bg: 'bg-purple-50 text-purple-700 dark:bg-purple-950/40 dark:text-purple-300 border-purple-200 dark:border-purple-800/50',
      dotColor: 'bg-purple-500',
    },
  };

  const sizes: Record<BadgeSize, string> = {
    sm: 'text-2xs px-2 py-0.5 gap-1',
    md: 'text-xs px-2.5 py-1 gap-1.5',
  };

  const currentVariant = variants[variant];

  return (
    <span
      className={cn(
        'inline-flex items-center font-medium rounded-full border',
        currentVariant.bg,
        sizes[size],
        className
      )}
      {...props}
    >
      {dot && (
        <span
          className={cn('w-1.5 h-1.5 rounded-full shrink-0', currentVariant.dotColor)}
        />
      )}
      <span>{children}</span>
    </span>
  );
};
