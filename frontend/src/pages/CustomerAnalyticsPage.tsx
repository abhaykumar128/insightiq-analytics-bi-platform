import React, { useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  Users,
  UserCheck,
  Repeat,
  MapPin,
  Sparkles,
  PieChart as PieIcon,
  Layers,
} from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import { DataTable } from '@/components/ui/DataTable';
import { ChartCard } from '@/charts/ChartCard';
import {
  analyticsService,
  type RFMSegment,
} from '@/services/analyticsService';
import { aiInsightsService, type AIInsight } from '@/services/aiInsightsService';
import type { TableColumn } from '@/types';
import { formatCurrency, formatNumber } from '@/utils/formatters';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const CustomerAnalyticsPage: React.FC = () => {
  const context = useOutletContext<AppLayoutContext | undefined>();
  const dateRange = context?.dateRange || 'all';

  const [insight, setInsight] = useState<AIInsight | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);

  const getCustomerMetrics = () => {
    if (dateRange === '30d') {
      const scale = 0.0635;
      return {
        label: 'Last 30 Days (August 2018)',
        totalBuyers: 6110,
        repeatRate: '3.8%',
        oneTimeBuyers: 5878,
        topMarket: 'São Paulo (43.2% GMV)',
        segments: analyticsService.getRFMSegments().map((s) => ({
          ...s,
          customerCount: Math.round(s.customerCount * scale),
        })),
      };
    }
    if (dateRange === '90d') {
      const scale = 0.1865;
      return {
        label: 'Last 90 Days (June - August 2018)',
        totalBuyers: 17920,
        repeatRate: '3.5%',
        oneTimeBuyers: 17293,
        topMarket: 'São Paulo (42.8% GMV)',
        segments: analyticsService.getRFMSegments().map((s) => ({
          ...s,
          customerCount: Math.round(s.customerCount * scale),
        })),
      };
    }
    if (dateRange === 'ytd') {
      const scale = 0.4662;
      return {
        label: 'Year to Date (January - August 2018)',
        totalBuyers: 44800,
        repeatRate: '3.3%',
        oneTimeBuyers: 43322,
        topMarket: 'São Paulo (42.4% GMV)',
        segments: analyticsService.getRFMSegments().map((s) => ({
          ...s,
          customerCount: Math.round(s.customerCount * scale),
        })),
      };
    }
    return {
      label: 'All Time (2016-2018)',
      totalBuyers: 96096,
      repeatRate: '3.1%',
      oneTimeBuyers: 93097,
      topMarket: 'São Paulo (42.0% GMV)',
      segments: analyticsService.getRFMSegments(),
    };
  };

  const { label, totalBuyers, repeatRate, oneTimeBuyers, topMarket, segments } = getCustomerMetrics();

  const handleGenerateAI = async () => {
    setIsGenerating(true);
    const res = await aiInsightsService.generateExecutiveInsight('Customer Intelligence', {
      totalBuyers,
      repeatCustomerRate: repeatRate,
      topStateConcentration: topMarket,
      activeDateRange: label,
      rfmChampions: '15% of buyers, avg spend R$ 345.80',
    });
    setInsight(res);
    setIsGenerating(false);
  };

  const rfmColumns: TableColumn<RFMSegment>[] = [
    {
      key: 'segment',
      label: 'RFM Segment',
      render: (val, row) => (
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: row.color }} />
          <span className="font-semibold text-slate-900 dark:text-slate-100">{String(val)}</span>
        </div>
      ),
    },
    {
      key: 'customerCount',
      label: 'Customer Volume',
      align: 'right',
      sortable: true,
      render: (val) => <span className="font-mono text-xs">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'percentage',
      label: 'Share of Base',
      align: 'right',
      render: (val) => <span className="font-mono text-xs font-semibold">{Number(val).toFixed(1)}%</span>,
    },
    {
      key: 'avgMonetary',
      label: 'Avg Spend (M)',
      align: 'right',
      render: (val) => <span className="font-mono text-xs text-emerald-600 dark:text-emerald-400 font-semibold">{formatCurrency(Number(val))}</span>,
    },
    {
      key: 'avgFrequency',
      label: 'Avg Orders (F)',
      align: 'right',
      render: (val) => <span className="font-mono text-xs">{Number(val).toFixed(1)}</span>,
    },
    {
      key: 'recencyDays',
      label: 'Avg Recency (R)',
      align: 'right',
      render: (val) => <span className="font-mono text-xs text-slate-500">{Number(val)} days</span>,
    },
    { key: 'description', label: 'Behavioral Description' },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
              Customer Intelligence & RFM Segmentation
            </h2>
            <Badge variant="default" size="sm">{label}</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Buyer lifetime patterns, cohort retention tendencies, RFM behavioral groups, and geographic density.
          </p>
        </div>

        <Button
          size="sm"
          variant="secondary"
          leftIcon={<Sparkles className="w-3.5 h-3.5 text-blue-500" />}
          onClick={handleGenerateAI}
          isLoading={isGenerating}
        >
          Generate Retention Insights
        </Button>
      </div>

      {/* AI Insight */}
      {insight && (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-5 rounded-xl border border-blue-200 dark:border-blue-900/50 bg-gradient-to-r from-blue-50/60 to-indigo-50/40 dark:from-blue-950/20 dark:to-indigo-950/20 shadow-sm space-y-3"
        >
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold text-blue-900 dark:text-blue-300 uppercase tracking-wider flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-blue-500" />
              Gemini Customer Intelligence Report
            </h3>
            <span className="text-2xs text-slate-400 font-mono">Generated {insight.generatedAt}</span>
          </div>
          <h4 className="text-sm font-bold text-slate-900 dark:text-slate-100">{insight.title}</h4>
          <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{insight.summary}</p>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-blue-100 dark:border-blue-900/30">
            <div>
              <p className="text-2xs font-bold text-blue-800 dark:text-blue-400 uppercase tracking-wider mb-1">Recommended Retention Levers</p>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1 list-disc list-inside">
                {insight.recommendations.map((r, i) => <li key={i}>{r}</li>)}
              </ul>
            </div>
            <div>
              <p className="text-2xs font-bold text-amber-700 dark:text-amber-400 uppercase tracking-wider mb-1">Customer Churn Risks</p>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1 list-disc list-inside">
                {insight.keyRisks.map((k, i) => <li key={i}>{k}</li>)}
              </ul>
            </div>
          </div>
        </motion.div>
      )}

      {/* KPI Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard label="Total Unique Buyers" value={formatNumber(totalBuyers)} change={9.1} trend="up" icon={<Users className="w-4 h-4" />} subtitle={label} />
        <KPICard label="Repeat Buyer Rate" value={repeatRate} trend="neutral" change={0.2} icon={<Repeat className="w-4 h-4" />} subtitle="Buyers with >1 orders" />
        <KPICard label="One-Time Buyers" value={formatNumber(oneTimeBuyers)} suffix="(96.9%)" icon={<UserCheck className="w-4 h-4" />} subtitle="Single transaction" />
        <KPICard label="Top Market Concentration" value={topMarket} icon={<MapPin className="w-4 h-4" />} subtitle="Primary state volume" />
      </div>

      {/* RFM Segmentation Table */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
              RFM (Recency, Frequency, Monetary) Customer Segmentation
            </h3>
            <p className="text-2xs text-slate-400">Behavioral grouping based on purchase recency, order frequency, and cumulative spend</p>
          </div>
          <Badge variant="violet" size="sm">5 Behavioral Cohorts</Badge>
        </div>

        <DataTable columns={rfmColumns} data={segments} pageSize={5} striped />
      </div>
    </motion.div>
  );
};
