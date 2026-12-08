import React, { useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  DollarSign,
  TrendingUp,
  CreditCard,
  Calendar,
  Sparkles,
  Download,
  Filter,
} from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { Button } from '@/components/ui/Button';
import {
  ChartCard,
  RevenueChart,
  OrdersChart,
  CategoryBarChart,
  PaymentPieChart,
} from '@/charts';
import { aiInsightsService, type AIInsight } from '@/services/aiInsightsService';
import { formatCurrency, formatNumber } from '@/utils/formatters';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const SalesAnalyticsPage: React.FC = () => {
  const context = useOutletContext<AppLayoutContext | undefined>();
  const dateRange = context?.dateRange || 'all';

  const [insight, setInsight] = useState<AIInsight | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);

  // Dynamic calculations based on global date range preset
  const getFilteredSalesData = () => {
    if (dateRange === '30d') {
      const scale = 0.0543;
      return {
        totalGMV: 837680,
        totalOrders: 6350,
        aov: 131.92,
        growth: '+6.2%',
        rangeLabel: 'Last 30 Days (August 2018)',
        revenueData: [
          { date: '2018-08-01', revenue: 198420, orders: 1510 },
          { date: '2018-08-10', revenue: 215300, orders: 1640 },
          { date: '2018-08-20', revenue: 209800, orders: 1580 },
          { date: '2018-08-29', revenue: 214160, orders: 1620 },
        ],
        categories: [
          { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: Math.round(1258681 * scale), orders: Math.round(9670 * scale), percentage: 14.8 },
          { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: Math.round(1205005 * scale), orders: Math.round(5624 * scale), percentage: 13.9 },
          { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: Math.round(1036988 * scale), orders: Math.round(11115 * scale), percentage: 11.2 },
          { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: Math.round(988048 * scale), orders: Math.round(8641 * scale), percentage: 10.8 },
          { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: Math.round(911954 * scale), orders: Math.round(7827 * scale), percentage: 9.8 },
        ],
        payments: [
          { type: 'Credit Card', value: Math.round(12542049 * scale), count: Math.round(76795 * scale), percentage: 74.5 },
          { type: 'Boleto', value: Math.round(2869361 * scale), count: Math.round(19784 * scale), percentage: 18.2 },
          { type: 'Voucher', value: Math.round(379436 * scale), count: Math.round(5775 * scale), percentage: 5.8 },
          { type: 'Debit Card', value: Math.round(217983 * scale), count: Math.round(1529 * scale), percentage: 1.5 },
        ],
      };
    }

    if (dateRange === '90d') {
      const scale = 0.1685;
      return {
        totalGMV: 2598311,
        totalOrders: 18590,
        aov: 139.77,
        growth: '+8.5%',
        rangeLabel: 'Last 90 Days (June - August 2018)',
        revenueData: [
          { date: '2018-06', revenue: 865124, orders: 6090 },
          { date: '2018-07', revenue: 895507, orders: 6150 },
          { date: '2018-08', revenue: 837680, orders: 6350 },
        ],
        categories: [
          { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: Math.round(1258681 * scale), orders: Math.round(9670 * scale), percentage: 14.5 },
          { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: Math.round(1205005 * scale), orders: Math.round(5624 * scale), percentage: 13.6 },
          { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: Math.round(1036988 * scale), orders: Math.round(11115 * scale), percentage: 11.5 },
          { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: Math.round(988048 * scale), orders: Math.round(8641 * scale), percentage: 11.0 },
          { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: Math.round(911954 * scale), orders: Math.round(7827 * scale), percentage: 10.1 },
        ],
        payments: [
          { type: 'Credit Card', value: Math.round(12542049 * scale), count: Math.round(76795 * scale), percentage: 74.1 },
          { type: 'Boleto', value: Math.round(2869361 * scale), count: Math.round(19784 * scale), percentage: 18.8 },
          { type: 'Voucher', value: Math.round(379436 * scale), count: Math.round(5775 * scale), percentage: 5.6 },
          { type: 'Debit Card', value: Math.round(217983 * scale), count: Math.round(1529 * scale), percentage: 1.5 },
        ],
      };
    }

    if (dateRange === 'ytd') {
      const scale = 0.4778;
      return {
        totalGMV: 7369897,
        totalOrders: 46720,
        aov: 157.75,
        growth: '+14.2%',
        rangeLabel: 'Year to Date (January - August 2018)',
        revenueData: [
          { date: '2018-01', revenue: 950033, orders: 7060 },
          { date: '2018-03', revenue: 983213, orders: 7010 },
          { date: '2018-05', revenue: 996518, orders: 6740 },
          { date: '2018-08', revenue: 837680, orders: 6350 },
        ],
        categories: [
          { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: Math.round(1258681 * scale), orders: Math.round(9670 * scale), percentage: 14.3 },
          { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: Math.round(1205005 * scale), orders: Math.round(5624 * scale), percentage: 13.5 },
          { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: Math.round(1036988 * scale), orders: Math.round(11115 * scale), percentage: 11.6 },
          { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: Math.round(988048 * scale), orders: Math.round(8641 * scale), percentage: 11.0 },
          { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: Math.round(911954 * scale), orders: Math.round(7827 * scale), percentage: 10.2 },
        ],
        payments: [
          { type: 'Credit Card', value: Math.round(12542049 * scale), count: Math.round(76795 * scale), percentage: 73.9 },
          { type: 'Boleto', value: Math.round(2869361 * scale), count: Math.round(19784 * scale), percentage: 19.0 },
          { type: 'Voucher', value: Math.round(379436 * scale), count: Math.round(5775 * scale), percentage: 5.6 },
          { type: 'Debit Card', value: Math.round(217983 * scale), count: Math.round(1529 * scale), percentage: 1.5 },
        ],
      };
    }

    // Default: 'all'
    return {
      totalGMV: 15422461.77,
      totalOrders: 99441,
      aov: 154.10,
      growth: '+12.4%',
      rangeLabel: 'All Time (2016-2018)',
      revenueData: [
        { date: '2017-01', revenue: 120712, orders: 800 },
        { date: '2017-03', revenue: 374344, orders: 2540 },
        { date: '2017-06', revenue: 433602, orders: 3130 },
        { date: '2017-09', revenue: 627730, orders: 4150 },
        { date: '2017-11', revenue: 1194882, orders: 7280 },
        { date: '2018-01', revenue: 950033, orders: 7060 },
        { date: '2018-03', revenue: 983213, orders: 7010 },
        { date: '2018-05', revenue: 996518, orders: 6740 },
        { date: '2018-08', revenue: 837680, orders: 6350 },
      ],
      categories: [
        { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: 1258681, orders: 9670, percentage: 14.1 },
        { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: 1205005, orders: 5624, percentage: 13.5 },
        { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: 1036988, orders: 11115, percentage: 11.6 },
        { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: 988048, orders: 8641, percentage: 11.0 },
        { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: 911954, orders: 7827, percentage: 10.2 },
      ],
      payments: [
        { type: 'Credit Card', value: 12542049, count: 76795, percentage: 73.9 },
        { type: 'Boleto', value: 2869361, count: 19784, percentage: 19.0 },
        { type: 'Voucher', value: 379436, count: 5775, percentage: 5.6 },
        { type: 'Debit Card', value: 217983, count: 1529, percentage: 1.5 },
      ],
    };
  };

  const { totalGMV, totalOrders, aov, growth, rangeLabel, revenueData, categories, payments } =
    getFilteredSalesData();

  const handleGenerateAI = async () => {
    setIsGenerating(true);
    const res = await aiInsightsService.generateExecutiveInsight('Sales', {
      totalGMV,
      totalOrders,
      aov,
      creditCardShare: `${payments[0].percentage}%`,
      activeDateRange: rangeLabel,
    });
    setInsight(res);
    setIsGenerating(false);
  };

  const handleExportCSV = () => {
    const csvContent =
      'data:text/csv;charset=utf-8,' +
      'Date,Revenue (BRL),Orders\n' +
      revenueData.map((r) => `${r.date},${r.revenue},${r.orders}`).join('\n');

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', `sales_analytics_${dateRange}_${Date.now()}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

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
              Sales & Revenue Analytics
            </h2>
            <Badge variant="default" size="sm">
              {rangeLabel}
            </Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Historical sales trajectory, seasonality, order volume, AOV trends, and payment method behavior.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Button
            size="sm"
            variant="secondary"
            leftIcon={<Sparkles className="w-3.5 h-3.5 text-blue-500" />}
            onClick={handleGenerateAI}
            isLoading={isGenerating}
          >
            Generate AI Insights
          </Button>
          <Button
            size="sm"
            variant="outline"
            leftIcon={<Download className="w-3.5 h-3.5" />}
            onClick={handleExportCSV}
          >
            Export Sales Data
          </Button>
        </div>
      </div>

      {/* AI Insight Card if generated */}
      {insight && (
        <motion.div
          initial={{ opacity: 0, scale: 0.98 }}
          animate={{ opacity: 1, scale: 1 }}
          className="p-5 rounded-xl border border-blue-200 dark:border-blue-900/50 bg-gradient-to-r from-blue-50/60 to-indigo-50/40 dark:from-blue-950/20 dark:to-indigo-950/20 shadow-sm space-y-3"
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-blue-500" />
              <h3 className="text-xs font-bold text-blue-900 dark:text-blue-300 uppercase tracking-wider">
                Gemini AI Executive Intelligence
              </h3>
            </div>
            <span className="text-2xs text-slate-400 font-mono">Generated {insight.generatedAt}</span>
          </div>

          <h4 className="text-sm font-bold text-slate-900 dark:text-slate-100">{insight.title}</h4>
          <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed">{insight.summary}</p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-blue-100 dark:border-blue-900/30">
            <div>
              <p className="text-2xs font-bold text-blue-800 dark:text-blue-400 uppercase tracking-wider mb-1">
                Strategic Recommendations
              </p>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1 list-disc list-inside">
                {insight.recommendations.map((rec, i) => (
                  <li key={i}>{rec}</li>
                ))}
              </ul>
            </div>
            <div>
              <p className="text-2xs font-bold text-amber-700 dark:text-amber-400 uppercase tracking-wider mb-1">
                Identified Vulnerabilities
              </p>
              <ul className="text-xs text-slate-600 dark:text-slate-300 space-y-1 list-disc list-inside">
                {insight.keyRisks.map((risk, i) => (
                  <li key={i}>{risk}</li>
                ))}
              </ul>
            </div>
          </div>
        </motion.div>
      )}

      {/* Sales KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          label="Total Net GMV"
          value={formatCurrency(totalGMV)}
          change={parseFloat(growth)}
          trend="up"
          icon={<DollarSign className="w-4 h-4" />}
          subtitle={`Merchandise value in ${rangeLabel}`}
        />
        <KPICard
          label="Total Confirmed Orders"
          value={formatNumber(totalOrders)}
          change={8.2}
          trend="up"
          icon={<TrendingUp className="w-4 h-4" />}
          subtitle="Non-canceled order count"
        />
        <KPICard
          label="Average Order Value"
          value={formatCurrency(aov)}
          change={-1.8}
          trend="down"
          icon={<Calendar className="w-4 h-4" />}
          subtitle="Average basket per transaction"
        />
        <KPICard
          label="Credit Card Share"
          value={`${payments[0].percentage}%`}
          change={0.5}
          trend="up"
          icon={<CreditCard className="w-4 h-4" />}
          subtitle="Dominant tender method"
        />
      </div>

      {/* Revenue and Orders Time-Series Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Revenue Trajectory"
          subtitle={`Monthly gross merchandise value (${rangeLabel})`}
        >
          <RevenueChart data={revenueData} />
        </ChartCard>

        <ChartCard
          title="Order Velocity"
          subtitle={`Confirmed purchase transactions (${rangeLabel})`}
        >
          <OrdersChart data={revenueData} />
        </ChartCard>
      </div>

      {/* Category Performance & Tender Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard
          title="Top Product Categories"
          subtitle={`Revenue ranking in ${rangeLabel}`}
        >
          <CategoryBarChart data={categories} />
        </ChartCard>

        <ChartCard
          title="Payment Tender Breakdown"
          subtitle={`Distribution of payment volume (${rangeLabel})`}
        >
          <PaymentPieChart data={payments} />
        </ChartCard>
      </div>
    </motion.div>
  );
};
