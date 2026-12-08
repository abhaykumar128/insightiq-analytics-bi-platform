import React, { useState, useEffect } from 'react';
import { Link, useNavigate, useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  DollarSign,
  ShoppingCart,
  TrendingUp,
  Users,
  Clock,
  Star,
  Download,
  RotateCw,
  Sparkles,
  UploadCloud,
  Compass,
  ArrowRight,
  AlertCircle,
  FileSpreadsheet,
  FolderKanban,
  Bot,
  Map,
  X,
} from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { DateRangeFilter, type DateRangePreset } from '@/components/filters/DateRangeFilter';
import { AnimatedDataJourney } from '@/components/onboarding/AnimatedDataJourney';
import { useWorkspace } from '@/context/WorkspaceContext';
import {
  ChartCard,
  RevenueChart,
  OrdersChart,
  CategoryBarChart,
  GeoDistributionChart,
  PaymentPieChart,
  OrderStatusPieChart,
} from '@/charts';
import { dashboardService, type DashboardData } from '@/services/dashboardService';
import { formatCurrency, formatNumber } from '@/utils/formatters';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const context = useOutletContext<AppLayoutContext | undefined>();
  const {
    workspaceLoaded,
    workspaceDatasets,
    activeDatasetId,
    activeUploadedDataset,
    activeDiscovery,
    restoredDatasetMissing,
    dismissMissingDatasetNotice,
    activityLog,
    roadmaps,
    selectActiveDataset,
    setIsSidebarTourOpen,
    seedSampleDataset,
    sendCopilotMessage,
  } = useWorkspace();
  const [localRange, setLocalRange] = useState<DateRangePreset>('all');
  const [seedingSample, setSeedingSample] = useState(false);
  const effectiveRange = context?.dateRange || localRange;

  const [data, setData] = useState<DashboardData | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isError, setIsError] = useState<boolean>(false);

  const fetchData = async (range: DateRangePreset) => {
    setIsLoading(true);
    setIsError(false);
    try {
      const result = await dashboardService.getDashboardData(range);
      setData(result);
    } catch {
      setIsError(true);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchData(effectiveRange);
  }, [effectiveRange, context?.refreshTrigger]);

  const handleRetry = () => {
    fetchData(effectiveRange);
  };

  const handleExportBrief = () => {
    if (!data) return;
    const csvContent =
      'data:text/csv;charset=utf-8,' +
      'Metric,Value,Unit\n' +
      `Total Net Revenue,${data.kpis.totalRevenue},BRL\n` +
      `Total Confirmed Orders,${data.kpis.totalOrders},Count\n` +
      `Average Order Value,${data.kpis.averageOrderValue},BRL\n` +
      `Total Registered Customers,${data.kpis.totalCustomers},Count\n` +
      `Late Delivery Rate,${data.kpis.lateDeliveryRate},%\n` +
      `Average Review Score,${data.kpis.averageReviewScore},Stars (1-5)\n` +
      `Active Date Range,${effectiveRange.toUpperCase()},Filter Preset\n` +
      `Generated At,${new Date().toISOString()},UTC\n`;

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `executive_brief_${effectiveRange}_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const isCustomDatasetActive = Boolean(activeUploadedDataset && activeDatasetId !== 'olist-brazil');
  const activeRoadmap = roadmaps.find((r) => r.dataset_id === activeDatasetId);
  const readyUseCases = activeDiscovery?.discovery?.use_cases?.filter((u) => u.readiness_status === 'ready') || [];

  const handleLoadSample = async () => {
    setSeedingSample(true);
    try {
      const ds = await seedSampleDataset();
      if (ds) {
        navigate('/data-discovery');
      }
    } finally {
      setSeedingSample(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      {/* Missing Restored Dataset Notice */}
      {restoredDatasetMissing && (
        <div className="p-3.5 rounded-xl border border-amber-300 dark:border-amber-800/60 bg-amber-50 dark:bg-amber-950/30 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2.5 text-xs text-amber-800 dark:text-amber-300">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <span>
              Your previously selected dataset is no longer active (it may have been archived or removed). Showing the Reference Warehouse instead.
            </span>
          </div>
          <div className="flex items-center gap-2 shrink-0">
            <Link to="/workspace/archived" className="text-xs font-semibold underline text-amber-800 dark:text-amber-300">
              View Archived
            </Link>
            <button onClick={dismissMissingDatasetNotice} className="p-1 rounded hover:bg-amber-200/40" aria-label="Dismiss notice">
              <X className="w-3.5 h-3.5 text-amber-700" />
            </button>
          </div>
        </div>
      )}

      {/* Adaptive State B/C: Active Uploaded Dataset Overview */}
      {isCustomDatasetActive && activeUploadedDataset && (
        <div className="p-5 rounded-2xl border border-blue-200 dark:border-blue-900/50 bg-gradient-to-br from-blue-50/80 via-white to-violet-50/60 dark:from-charcoal-900 dark:via-charcoal-900 dark:to-charcoal-950 shadow-sm space-y-4">
          <div className="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="space-y-1.5">
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="violet" size="sm" dot>Active Dataset Workspace</Badge>
                <Badge variant="info" size="sm">{activeUploadedDataset.file_format.toUpperCase()}</Badge>
                <Badge variant="success" size="sm">Domain: {activeUploadedDataset.detected_domain}</Badge>
                {activeUploadedDataset.data_quality_score !== null && (
                  <Badge variant={activeUploadedDataset.data_quality_score >= 85 ? 'success' : 'warning'} size="sm">
                    Quality {activeUploadedDataset.data_quality_score.toFixed(1)}%
                  </Badge>
                )}
              </div>
              <h2 className="text-xl font-bold text-slate-900 dark:text-slate-100 flex items-center gap-2">
                <FileSpreadsheet className="w-5 h-5 text-blue-500" />
                {activeUploadedDataset.dataset_name}
              </h2>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                {activeDiscovery?.discovery?.ai_summary?.what_this_data_is ||
                  `${activeUploadedDataset.row_count.toLocaleString()} rows × ${activeUploadedDataset.column_count} columns · Stored permanently on backend (${activeUploadedDataset.size_formatted}).`}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <Button size="sm" variant="primary" leftIcon={<Sparkles className="w-3.5 h-3.5" />} onClick={() => navigate('/data-discovery')}>
                What Can I Do With This Data?
              </Button>
              <Button size="sm" variant="outline" leftIcon={<Bot className="w-3.5 h-3.5" />} onClick={() => navigate('/ai-copilot')}>
                Ask AI Copilot
              </Button>
              <Button size="sm" variant="outline" onClick={() => selectActiveDataset('olist-brazil')}>
                View Olist Warehouse
              </Button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="p-3.5 rounded-xl bg-white/90 dark:bg-charcoal-950/70 border border-slate-200 dark:border-charcoal-800">
              <div className="text-2xs font-semibold uppercase text-slate-400">Verified Structure</div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 mt-1">
                {activeUploadedDataset.file_classification.includes('document') || activeUploadedDataset.file_classification === 'unstructured_text'
                  ? `${activeDiscovery?.discovery?.document_analysis?.page_count || activeUploadedDataset.row_count} extracted units/pages`
                  : `${activeUploadedDataset.row_count.toLocaleString()} rows · ${activeUploadedDataset.column_count} columns`}
              </div>
              <div className="text-2xs text-slate-500 mt-0.5">
                {activeUploadedDataset.ai_analysis_status === 'completed'
                  ? `${readyUseCases.length} ready-to-run use cases discovered`
                  : 'Run AI Discovery to inspect use cases & roadmap'}
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-white/90 dark:bg-charcoal-950/70 border border-slate-200 dark:border-charcoal-800">
              <div className="flex items-center justify-between text-2xs font-semibold uppercase text-slate-400">
                <span>Analytics Roadmap</span>
                <Map className="w-3.5 h-3.5 text-blue-500" />
              </div>
              <div className="text-sm font-bold text-slate-900 dark:text-slate-100 mt-1">
                {activeRoadmap
                  ? `${activeRoadmap.steps.filter((s) => s.status === 'completed').length} / ${activeRoadmap.steps.length} steps (${activeRoadmap.completion_pct.toFixed(0)}%)`
                  : `${activeDiscovery?.discovery?.roadmap_steps?.length || 0} guided steps ready`}
              </div>
              <Link to="/data-discovery" className="inline-flex items-center gap-1 text-2xs font-semibold text-blue-600 dark:text-blue-400 mt-1 hover:underline">
                Open Step-by-Step Roadmap <ArrowRight className="w-3 h-3" />
              </Link>
            </div>

            <div className="p-3.5 rounded-xl bg-white/90 dark:bg-charcoal-950/70 border border-slate-200 dark:border-charcoal-800">
              <div className="text-2xs font-semibold uppercase text-slate-400">Suggested AI Question</div>
              <p className="text-xs text-slate-700 dark:text-slate-300 mt-1 line-clamp-2">
                {activeDiscovery?.discovery?.suggested_questions?.[0] || `Summarize the key patterns and data quality issues in ${activeUploadedDataset.dataset_name}.`}
              </p>
              <button
                onClick={() => {
                  const q = activeDiscovery?.discovery?.suggested_questions?.[0] || `Summarize the key patterns in ${activeUploadedDataset.dataset_name}.`;
                  void sendCopilotMessage(q);
                  navigate('/ai-copilot');
                }}
                className="inline-flex items-center gap-1 text-2xs font-semibold text-violet-600 dark:text-violet-400 mt-1 hover:underline"
              >
                Ask Copilot Now <ArrowRight className="w-3 h-3" />
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Adaptive State A (New User) or State D (Returning User) */}
      {!isCustomDatasetActive && workspaceLoaded && (
        workspaceDatasets.length === 0 ? (
          <div className="p-5 rounded-2xl border border-slate-200 dark:border-charcoal-800 bg-gradient-to-r from-blue-50/70 via-white to-emerald-50/60 dark:from-charcoal-900 dark:via-charcoal-900 dark:to-charcoal-950 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="space-y-1.5 max-w-2xl">
              <Badge variant="info" size="sm" dot>Getting Started with InsightIQ</Badge>
              <h3 className="text-lg font-bold text-slate-900 dark:text-slate-100">
                Upload Any Dataset or Document to Discover Insights Step by Step
              </h3>
              <p className="text-xs text-slate-600 dark:text-slate-400">
                Drop in a CSV, Excel workbook, JSON, Parquet, PDF, DOCX, or TXT file. InsightIQ saves it permanently, profiles quality, explains what you can do with it, builds a personalized analytics roadmap, and lets you ask questions in plain English.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2 shrink-0">
              <Button size="sm" variant="primary" leftIcon={<UploadCloud className="w-3.5 h-3.5" />} onClick={() => navigate('/data-ingestion')}>
                Upload Dataset
              </Button>
              <Button size="sm" variant="outline" isLoading={seedingSample} leftIcon={<Sparkles className="w-3.5 h-3.5" />} onClick={handleLoadSample}>
                Try Sample Dataset
              </Button>
              <Button size="sm" variant="outline" leftIcon={<Compass className="w-3.5 h-3.5" />} onClick={() => setIsSidebarTourOpen(true)}>
                Guided Tour
              </Button>
            </div>
          </div>
        ) : (
          <div className="p-4 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="space-y-1">
              <div className="flex items-center gap-2">
                <FolderKanban className="w-4 h-4 text-blue-500" />
                <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">
                  Continue Where You Left Off ({workspaceDatasets.length} Persistent {workspaceDatasets.length === 1 ? 'Dataset' : 'Datasets'})
                </h3>
              </div>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Your uploaded files, AI discoveries, roadmaps, and chats are safely persisted. Pick a dataset below or view all workspace history.
              </p>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              {workspaceDatasets.slice(0, 3).map((ds) => (
                <Button
                  key={ds.dataset_id}
                  size="sm"
                  variant="outline"
                  onClick={() => {
                    void selectActiveDataset(ds.dataset_id);
                    navigate('/data-discovery');
                  }}
                >
                  {ds.dataset_name} ({ds.file_format.toUpperCase()})
                </Button>
              ))}
              <Link to="/workspace/datasets" className="text-xs font-semibold text-blue-600 dark:text-blue-400 hover:underline px-2">
                All Datasets ({activityLog.length} events) →
              </Link>
            </div>
          </div>
        )
      )}

      {/* Animated End-to-End Platform Journey */}
      <AnimatedDataJourney />

      {!isCustomDatasetActive && (
        <>
      {/* Executive Welcome & Actions Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-1">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              Executive Overview
            </h2>
            <Badge variant="violet" size="sm" dot>Live Telemetry</Badge>
            <span className="text-2xs font-mono px-2 py-0.5 rounded bg-slate-100 dark:bg-charcoal-800 text-slate-500">
              Range: {effectiveRange === 'all' ? 'All Time (2016-18)' : effectiveRange === 'ytd' ? 'YTD 2018' : effectiveRange === '90d' ? 'Last 90 Days' : 'Last 30 Days'}
            </span>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Standardized Kimball dimensional warehouse metrics for Olist Brazilian E-Commerce operations.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {/* Quick Date Range Toggle (if header filter hidden on small screens) */}
          <div className="lg:hidden">
            <DateRangeFilter
              value={effectiveRange}
              onChange={(newRange) => {
                setLocalRange(newRange);
                context?.setDateRange?.(newRange);
              }}
            />
          </div>

          <Button
            size="sm"
            variant="outline"
            leftIcon={<RotateCw className="w-3.5 h-3.5" />}
            onClick={() => fetchData(effectiveRange)}
            isLoading={isLoading}
          >
            Refresh
          </Button>
          <Button
            size="sm"
            variant="primary"
            leftIcon={<Download className="w-3.5 h-3.5" />}
            onClick={handleExportBrief}
          >
            Export Brief
          </Button>
        </div>
      </div>

      {/* 6 Executive KPI Cards Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-3.5">
        <KPICard
          label="Total Revenue"
          value={data ? formatCurrency(data.kpis.totalRevenue) : '—'}
          change={data?.kpis.revenueChange}
          trend={data ? (data.kpis.revenueChange >= 0 ? 'up' : 'down') : 'neutral'}
          icon={<DollarSign className="w-4 h-4" />}
          isLoading={isLoading}
        />
        <KPICard
          label="Total Orders"
          value={data ? formatNumber(data.kpis.totalOrders) : '—'}
          change={data?.kpis.ordersChange}
          trend={data ? (data.kpis.ordersChange >= 0 ? 'up' : 'down') : 'neutral'}
          icon={<ShoppingCart className="w-4 h-4" />}
          isLoading={isLoading}
        />
        <KPICard
          label="Avg Order Value"
          value={data ? formatCurrency(data.kpis.averageOrderValue) : '—'}
          change={data?.kpis.aovChange}
          trend="down"
          icon={<TrendingUp className="w-4 h-4" />}
          isLoading={isLoading}
        />
        <KPICard
          label="Total Customers"
          value={data ? formatNumber(data.kpis.totalCustomers) : '—'}
          change={data?.kpis.customersChange}
          trend="up"
          icon={<Users className="w-4 h-4" />}
          isLoading={isLoading}
        />
        <KPICard
          label="Late Delivery Rate"
          value={data ? `${data.kpis.lateDeliveryRate}%` : '—'}
          change={data?.kpis.lateDeliveryChange}
          trend="down"
          changeLabel="improvement"
          icon={<Clock className="w-4 h-4" />}
          isLoading={isLoading}
        />
        <KPICard
          label="Avg Review Score"
          value={data ? `${data.kpis.averageReviewScore} / 5` : '—'}
          change={data?.kpis.reviewScoreChange}
          trend="up"
          changeLabel="99.2K ratings"
          icon={<Star className="w-4 h-4 text-amber-500" />}
          isLoading={isLoading}
        />
      </div>

      {/* Primary Charts Row: Revenue Over Time & Orders Over Time */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ChartCard
            title="Revenue Trajectory Over Time"
            subtitle="Aggregated monthly Gross Merchandise Value (GMV) in BRL"
            isLoading={isLoading}
            isError={isError}
            onRetry={handleRetry}
            heightClass="h-72"
            action={
              <Badge variant="info" size="sm">
                Monthly GMV
              </Badge>
            }
          >
            {data && <RevenueChart data={data.revenueOverTime} />}
          </ChartCard>
        </div>

        <div>
          <ChartCard
            title="Order Volume by Month"
            subtitle="Total unique customer orders placed"
            isLoading={isLoading}
            isError={isError}
            onRetry={handleRetry}
            heightClass="h-72"
            action={
              <Badge variant="default" size="sm">
                Order Count
              </Badge>
            }
          >
            {data && <OrdersChart data={data.revenueOverTime} />}
          </ChartCard>
        </div>
      </div>

      {/* Secondary Charts Row: Top Product Categories & Geographic Revenue Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Top Product Categories by Revenue"
          subtitle="Top contributing catalog categories in Brazilian Reais"
          isLoading={isLoading}
          isError={isError}
          onRetry={handleRetry}
          heightClass="h-72"
        >
          {data && <CategoryBarChart data={data.topCategories} />}
        </ChartCard>

        <ChartCard
          title="Geographic Revenue Distribution (Top States)"
          subtitle="Customer location share across Brazilian federative units"
          isLoading={isLoading}
          isError={isError}
          onRetry={handleRetry}
          heightClass="h-72"
        >
          {data && <GeoDistributionChart data={data.geoDistribution} />}
        </ChartCard>
      </div>

      {/* Tertiary Charts Row: Payment Method Breakdown & Order Status Distribution */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <ChartCard
          title="Payment Method Breakdown"
          subtitle="Transaction tender volume split (BRL)"
          isLoading={isLoading}
          isError={isError}
          onRetry={handleRetry}
          heightClass="h-64"
        >
          {data && <PaymentPieChart data={data.paymentDistribution} />}
        </ChartCard>

        <ChartCard
          title="Order Fulfillment Status"
          subtitle="Status breakdown across 99.4K lifetime orders"
          isLoading={isLoading}
          isError={isError}
          onRetry={handleRetry}
          heightClass="h-64"
        >
          {data && <OrderStatusPieChart data={data.orderStatusDistribution} />}
        </ChartCard>

        {/* Operational Highlights Card */}
        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900/90 shadow-sm flex flex-col justify-between space-y-4">
          <div>
            <div className="flex items-center justify-between">
              <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                Logistics & Warehouse SLA
              </h3>
              <Sparkles className="w-4 h-4 text-blue-500" />
            </div>
            <p className="text-2xs text-slate-500 dark:text-slate-400 mt-0.5">
              Fulfillment performance indicators
            </p>

            <div className="space-y-3.5 mt-4">
              <div>
                <div className="flex justify-between text-xs mb-1 font-medium">
                  <span className="text-slate-600 dark:text-slate-400">On-Time Deliveries</span>
                  <span className="text-emerald-600 font-semibold">92.1%</span>
                </div>
                <div className="w-full bg-slate-100 dark:bg-charcoal-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-emerald-500 h-full rounded-full" style={{ width: '92.1%' }} />
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1 font-medium">
                  <span className="text-slate-600 dark:text-slate-400">Late Deliveries</span>
                  <span className="text-rose-500 font-semibold">7.9%</span>
                </div>
                <div className="w-full bg-slate-100 dark:bg-charcoal-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-rose-500 h-full rounded-full" style={{ width: '7.9%' }} />
                </div>
              </div>

              <div>
                <div className="flex justify-between text-xs mb-1 font-medium">
                  <span className="text-slate-600 dark:text-slate-400">Order Cancellation Rate</span>
                  <span className="text-slate-700 dark:text-slate-300 font-semibold">0.63%</span>
                </div>
                <div className="w-full bg-slate-100 dark:bg-charcoal-800 h-2 rounded-full overflow-hidden">
                  <div className="bg-slate-400 h-full rounded-full" style={{ width: '0.63%' }} />
                </div>
              </div>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between text-2xs text-slate-500 dark:text-slate-400">
            <span>Avg Transit Time:</span>
            <span className="font-semibold text-slate-800 dark:text-slate-200">12.5 days</span>
          </div>
        </div>
      </div>
        </>
      )}
    </motion.div>
  );
};
