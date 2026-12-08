import React, { useState, useCallback } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from '@/components/navigation/Sidebar';
import { Header } from '@/components/navigation/Header';
import { useSidebar } from '@/hooks/useSidebar';
import { useTheme } from '@/hooks/useTheme';
import type { DateRangePreset } from '@/components/filters';
import { useWorkspace } from '@/context/WorkspaceContext';
import { WelcomeModal } from '@/components/onboarding/WelcomeModal';
import { InteractiveTourOverlay } from '@/components/onboarding/InteractiveTourOverlay';
import { GlossaryModal } from '@/components/onboarding/PageHelpButton';

export interface AppLayoutContext {
  dateRange: DateRangePreset;
  setDateRange: (range: DateRangePreset) => void;
  dataset: string;
  setDataset: (dataset: string) => void;
  refreshTrigger: number;
  triggerRefresh: () => void;
}

export const AppLayout: React.FC = () => {
  const { collapsed, toggle } = useSidebar();
  const { theme, toggleTheme } = useTheme();
  const { activeDatasetId, selectActiveDataset } = useWorkspace();

  const [dateRange, setDateRange] = useState<DateRangePreset>('all');
  const [lastRefreshed, setLastRefreshed] = useState<string>('Just now');
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [refreshTrigger, setRefreshTrigger] = useState<number>(0);

  const handleDatasetChange = useCallback(
    (nextDataset: string) => {
      void selectActiveDataset(nextDataset);
    },
    [selectActiveDataset]
  );

  const handleRefresh = useCallback(() => {
    setIsRefreshing(true);
    setRefreshTrigger((prev) => prev + 1);
    setLastRefreshed('Refreshing...');

    setTimeout(() => {
      setIsRefreshing(false);
      setLastRefreshed(new Intl.DateTimeFormat('en-US', { hour: '2-digit', minute: '2-digit', second: '2-digit' }).format(new Date()));
    }, 400);
  }, []);

  return (
    <div className="flex h-screen w-full overflow-hidden bg-slate-50 dark:bg-charcoal-950 text-slate-900 dark:text-slate-100 font-sans">
      {/* Sidebar Navigation */}
      <Sidebar collapsed={collapsed} onToggle={toggle} />

      {/* Main Content Area */}
      <div className="flex flex-col flex-1 min-w-0 overflow-hidden">
        {/* Header Bar with Global Filters */}
        <Header
          theme={theme}
          onToggleTheme={toggleTheme}
          dateRange={dateRange}
          onDateRangeChange={setDateRange}
          dataset={activeDatasetId}
          onDatasetChange={handleDatasetChange}
          lastRefreshed={lastRefreshed}
          onRefresh={handleRefresh}
          isRefreshing={isRefreshing}
        />

        {/* Dynamic Outlet */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 md:p-8 space-y-6">
          <Outlet
            context={
              {
                dateRange,
                setDateRange,
                dataset: activeDatasetId,
                setDataset: handleDatasetChange,
                refreshTrigger,
                triggerRefresh: handleRefresh,
              } satisfies AppLayoutContext
            }
          />
        </main>
      </div>

      {/* Onboarding, Guided Sidebar Tour & Business Glossary Overlays */}
      <WelcomeModal />
      <InteractiveTourOverlay />
      <GlossaryModal />
    </div>
  );
};
