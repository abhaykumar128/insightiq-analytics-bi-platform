import React, { forwardRef } from 'react';
import { Calendar } from 'lucide-react';
import { cn } from '@/utils/cn';

export interface DatePickerProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  helperText?: string;
  errorMessage?: string;
}

export const DatePicker = forwardRef<HTMLInputElement, DatePickerProps>(
  ({ className, label, helperText, errorMessage, id, disabled, ...props }, ref) => {
    const inputId = id || (label ? label.toLowerCase().replace(/\s+/g, '-') : undefined);

    return (
      <div className="w-full space-y-1.5">
        {label && (
          <label
            htmlFor={inputId}
            className="block text-xs font-semibold text-slate-700 dark:text-slate-300 tracking-wide uppercase"
          >
            {label}
          </label>
        )}
        <div className="relative">
          <input
            type="date"
            id={inputId}
            ref={ref}
            disabled={disabled}
            className={cn(
              'block w-full rounded-lg border bg-white dark:bg-charcoal-900 text-slate-900 dark:text-slate-100 text-sm px-3.5 py-2 pl-9 focus:outline-none focus:ring-2 focus:ring-offset-1 transition-colors duration-150',
              errorMessage
                ? 'border-red-500 focus:ring-red-500 focus:border-red-500'
                : 'border-slate-300 dark:border-charcoal-700 focus:ring-blue-500 focus:border-blue-500',
              disabled && 'opacity-60 bg-slate-50 dark:bg-charcoal-800 cursor-not-allowed',
              className
            )}
            {...props}
          />
          <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
            <Calendar className="w-4 h-4" />
          </div>
        </div>
        {errorMessage ? (
          <p className="text-xs text-red-500">{errorMessage}</p>
        ) : helperText ? (
          <p className="text-xs text-slate-500 dark:text-slate-400">{helperText}</p>
        ) : null}
      </div>
    );
  }
);

DatePicker.displayName = 'DatePicker';
