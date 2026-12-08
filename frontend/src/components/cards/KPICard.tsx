import React from 'react';
import { motion } from 'framer-motion';
import { ArrowUpRight, ArrowDownRight, Minus } from 'lucide-react';
import { cn } from '@/utils/cn';

export interface KPICardProps {
  label: string;
  value: string | number;
  change?: number;
  changeLabel?: string;
  trend?: 'up' | 'down' | 'neutral';
  icon?: React.ReactNode;
  prefix?: string;
  suffix?: string;
  subtitle?: string;
  isLoading?: boolean;
  className?: string;
}

export const KPICard: React.FC<KPICardProps> = ({
  label,
  value,
  change,
  changeLabel = 'vs last period',
  trend,
  icon,
  prefix,
  suffix,
  subtitle,
  isLoading = false,
  className,
}) => {
  if (isLoading) {
    return (
      <div className={cn('p-5 rounded-xl border border-slate-200 dark:border-charcoal-700 bg-white dark:bg-charcoal-900 shadow-sm animate-pulse space-y-3', className)}>
        <div className="flex items-center justify-between">
          <div className="h-3 w-24 bg-slate-200 dark:bg-charcoal-700 rounded" />
          <div className="w-8 h-8 rounded-lg bg-slate-200 dark:bg-charcoal-700" />
        </div>
        <div className="h-7 w-32 bg-slate-200 dark:bg-charcoal-700 rounded" />
        <div className="h-3 w-20 bg-slate-200 dark:bg-charcoal-700 rounded" />
      </div>
    );
  }

  const effectiveTrend = trend || (change !== undefined ? (change > 0 ? 'up' : change < 0 ? 'down' : 'neutral') : undefined);

  return (
    <motion.div
      whileHover={{ y: -2, transition: { duration: 0.15 } }}
      className={cn(
        'relative overflow-hidden p-5 rounded-xl border border-slate-200 dark:border-charcoal-700/80 bg-white dark:bg-charcoal-900/90 shadow-sm transition-all duration-200',
        'hover:border-slate-300 dark:hover:border-charcoal-600 hover:shadow-md',
        className
      )}
    >
      <div className="flex items-center justify-between gap-2 mb-3">
        <span className="text-xs font-medium text-slate-500 dark:text-slate-400 tracking-wide uppercase">
          {label}
        </span>
        {icon && (
          <div className="w-8 h-8 rounded-lg bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
            {icon}
          </div>
        )}
      </div>

      <div className="flex items-baseline gap-1 my-1">
        {prefix && <span className="text-sm font-medium text-slate-500 dark:text-slate-400">{prefix}</span>}
        <span className="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-50">
          {value}
        </span>
        {suffix && <span className="text-xs font-normal text-slate-500 dark:text-slate-400">{suffix}</span>}
      </div>

      {subtitle && (
        <p className="text-2xs text-slate-500 dark:text-slate-400 mt-0.5 truncate">
          {subtitle}
        </p>
      )}

      {(change !== undefined || effectiveTrend) && (
        <div className="flex items-center gap-1.5 mt-3 text-xs">
          {effectiveTrend === 'up' && (
            <span className="inline-flex items-center text-emerald-600 dark:text-emerald-400 font-medium">
              <ArrowUpRight className="w-3.5 h-3.5 mr-0.5" />
              {change !== undefined ? `+${Math.abs(change)}%` : 'Trending up'}
            </span>
          )}
          {effectiveTrend === 'down' && (
            <span className="inline-flex items-center text-rose-600 dark:text-rose-400 font-medium">
              <ArrowDownRight className="w-3.5 h-3.5 mr-0.5" />
              {change !== undefined ? `-${Math.abs(change)}%` : 'Trending down'}
            </span>
          )}
          {effectiveTrend === 'neutral' && (
            <span className="inline-flex items-center text-slate-500 dark:text-slate-400 font-medium">
              <Minus className="w-3.5 h-3.5 mr-0.5" />
              {change !== undefined ? `0%` : 'Stable'}
            </span>
          )}
          <span className="text-slate-400 dark:text-slate-500 text-2xs truncate">
            {changeLabel}
          </span>
        </div>
      )}
    </motion.div>
  );
};
