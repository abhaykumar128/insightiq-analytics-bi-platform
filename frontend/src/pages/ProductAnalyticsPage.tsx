import React from 'react';
import { useOutletContext } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Package, Award, Sparkles, Tags, Star, BarChart3 } from 'lucide-react';
import { KPICard } from '@/components/cards/KPICard';
import { Badge } from '@/components/ui/Badge';
import { DataTable } from '@/components/ui/DataTable';
import { ChartCard, CategoryBarChart } from '@/charts';
import { analyticsService, type TopProductItem } from '@/services/analyticsService';
import type { TableColumn } from '@/types';
import { formatCurrency, formatNumber } from '@/utils/formatters';
import type { AppLayoutContext } from '@/layouts/AppLayout';

export const ProductAnalyticsPage: React.FC = () => {
  const context = useOutletContext<AppLayoutContext | undefined>();
  const dateRange = context?.dateRange || 'all';

  const getProductMetrics = () => {
    let scale = 1.0;
    let label = 'All Time (2016-2018)';
    if (dateRange === '30d') {
      scale = 0.0543;
      label = 'Last 30 Days (August 2018)';
    } else if (dateRange === '90d') {
      scale = 0.1685;
      label = 'Last 90 Days (June - August 2018)';
    } else if (dateRange === 'ytd') {
      scale = 0.4778;
      label = 'Year to Date (January - August 2018)';
    }

    const baseCategories = [
      { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: 1258681, orders: 9670, percentage: 14.1 },
      { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: 1205005, orders: 5624, percentage: 13.5 },
      { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: 1036988, orders: 11115, percentage: 11.6 },
      { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: 988048, orders: 8641, percentage: 11.0 },
      { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: 911954, orders: 7827, percentage: 10.2 },
      { category: 'moveis_decoracao', displayName: 'Furniture & Decor', revenue: 729762, orders: 8334, percentage: 8.2 },
      { category: 'utilidades_domesticas', displayName: 'Housewares', revenue: 632248, orders: 6964, percentage: 7.1 },
    ];

    const scaledCategories = baseCategories.map((c) => ({
      ...c,
      revenue: Math.round(c.revenue * scale),
      orders: Math.round(c.orders * scale),
    }));

    const scaledProducts = analyticsService.getTopProducts().map((p) => ({
      ...p,
      unitsSold: Math.max(1, Math.round(p.unitsSold * scale)),
      revenue: Math.round(p.revenue * scale),
    }));

    return {
      scale,
      label,
      categories: scaledCategories,
      topProducts: scaledProducts,
      uniqueProducts: Math.max(1200, Math.round(32951 * (scale < 1 ? Math.sqrt(scale) : 1))),
      lineItemsSold: Math.round(112650 * scale),
      topCategoryRevenue: formatCurrency(scaledCategories[0].revenue),
    };
  };

  const { label, categories, topProducts, uniqueProducts, lineItemsSold, topCategoryRevenue } =
    getProductMetrics();

  const columns: TableColumn<TopProductItem>[] = [
    {
      key: 'productName',
      label: 'Product Title',
      sortable: true,
      render: (val, row) => (
        <div className="flex flex-col">
          <span className="font-semibold text-slate-900 dark:text-slate-100">{String(val)}</span>
          <span className="text-2xs font-mono text-slate-400">{row.id}</span>
        </div>
      ),
    },
    {
      key: 'category',
      label: 'Category',
      render: (val) => (
        <Badge variant="default" size="sm">
          {String(val)}
        </Badge>
      ),
    },
    {
      key: 'unitsSold',
      label: 'Units Sold',
      sortable: true,
      align: 'right',
      render: (val) => <span className="font-mono text-xs font-semibold">{formatNumber(Number(val))}</span>,
    },
    {
      key: 'revenue',
      label: 'Revenue (BRL)',
      sortable: true,
      align: 'right',
      render: (val) => <span className="font-mono text-xs text-blue-600 dark:text-blue-400 font-bold">{formatCurrency(Number(val))}</span>,
    },
    {
      key: 'avgPrice',
      label: 'Avg Unit Price',
      align: 'right',
      render: (val) => <span className="font-mono text-xs">{formatCurrency(Number(val))}</span>,
    },
    {
      key: 'avgRating',
      label: 'Customer Rating',
      sortable: true,
      render: (val) => (
        <div className="flex items-center gap-1 font-mono text-xs">
          <Star className="w-3.5 h-3.5 text-amber-500 fill-amber-500" />
          <span className="font-semibold">{Number(val).toFixed(1)}</span>
        </div>
      ),
    },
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
              Product Catalog & Category Performance
            </h2>
            <Badge variant="default" size="sm">{label}</Badge>
          </div>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
            Catalog unit sales, category GMV contribution ranking, customer rating distributions, and Pareto concentration.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard label="Total Unique Products" value={formatNumber(uniqueProducts)} icon={<Package className="w-4 h-4" />} subtitle={label} />
        <KPICard label="Total Line Items Sold" value={formatNumber(lineItemsSold)} icon={<Tags className="w-4 h-4" />} subtitle="Order items fulfilled" />
        <KPICard label="Active Categories" value="71 Categories" icon={<Sparkles className="w-4 h-4" />} subtitle="Marketplace taxonomies" />
        <KPICard label="Top Category Revenue" value={topCategoryRevenue} suffix="(Health & Beauty)" icon={<Award className="w-4 h-4" />} subtitle="Leading segment" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ChartCard
            title="Category Revenue Contribution Ranking"
            subtitle="Top generating category volume in Brazilian Reais (BRL)"
            heightClass="h-72"
          >
            <CategoryBarChart data={categories} />
          </ChartCard>
        </div>

        <div className="p-5 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm space-y-4">
          <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
            Pareto Category Distribution
          </h3>
          <p className="text-xs text-slate-500">
            Top 5 categories generate <strong>60.4%</strong> of all marketplace merchandise sales.
          </p>

          <div className="space-y-2.5 pt-2">
            {categories.slice(0, 5).map((cat, i) => (
              <div key={i} className="flex items-center justify-between text-xs">
                <span className="text-slate-700 dark:text-slate-300 font-medium">{cat.displayName}</span>
                <span className="font-mono text-blue-500 font-semibold">{cat.percentage}%</span>
              </div>
            ))}
          </div>

          <div className="pt-3 border-t border-slate-100 dark:border-charcoal-800 text-2xs text-slate-400">
            <span>Average items per order: <strong>1.14 items</strong></span>
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
              Top Selling Product SKUs
            </h3>
            <p className="text-2xs text-slate-400">Ranked by total historical units sold and revenue generation</p>
          </div>
          <Badge variant="violet" size="sm">Catalog Leaders</Badge>
        </div>

        <DataTable columns={columns} data={topProducts} pageSize={7} striped />
      </div>
    </motion.div>
  );
};
