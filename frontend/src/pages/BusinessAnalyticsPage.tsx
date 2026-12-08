import React from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Users, Package, DollarSign, Truck, ArrowRight, BarChart3 } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';

export const BusinessAnalyticsPage: React.FC = () => {
  const navigate = useNavigate();

  const sections = [
    {
      title: 'Sales & Revenue Analytics',
      desc: 'GMV trajectory, order volumes, payment method split (Credit Card, Boleto), and installment profiles.',
      icon: DollarSign,
      path: '/sales-analytics',
      stat: 'R$ 15.42M Total Revenue',
      badge: 'Sales',
    },
    {
      title: 'Customer Intelligence',
      desc: 'Unique buyers, repeat purchasing rate (3.1%), geographical state distribution, and cohort behavior.',
      icon: Users,
      path: '/customer-analytics',
      stat: '96,096 Unique Buyers',
      badge: 'Customers',
    },
    {
      title: 'Product & Catalog Analytics',
      desc: 'Catalog category performance, top products, units sold, and category rating distributions.',
      icon: Package,
      path: '/product-analytics',
      stat: '32,951 Unique Products',
      badge: 'Products',
    },
    {
      title: 'Operational & Logistics SLA',
      desc: 'Carrier transit times, on-time delivery rate (92.1%), late delivery root-cause, and cancellations.',
      icon: Truck,
      path: '/operational-analytics',
      stat: '12.5 Days Avg Delivery',
      badge: 'Logistics',
    },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 6 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.2 }}
      className="space-y-6"
    >
      <div>
        <h2 className="text-xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
          Business Analytics Hub
        </h2>
        <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
          Deep-dive specialized business intelligence domains derived from the PostgreSQL warehouse views.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {sections.map((sec, i) => {
          const Icon = sec.icon;
          return (
            <div
              key={i}
              className="p-6 rounded-xl border border-slate-200 dark:border-charcoal-800 bg-white dark:bg-charcoal-900 shadow-sm flex flex-col justify-between space-y-4 hover:border-slate-300 dark:hover:border-charcoal-700 transition-all group"
            >
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <div className="w-10 h-10 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center">
                    <Icon className="w-5 h-5" />
                  </div>
                  <Badge variant="default" size="sm">{sec.badge}</Badge>
                </div>
                <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">
                  {sec.title}
                </h3>
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed">
                  {sec.desc}
                </p>
              </div>

              <div className="pt-4 border-t border-slate-100 dark:border-charcoal-800 flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">
                  {sec.stat}
                </span>
                <Button
                  size="sm"
                  variant="outline"
                  rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                  onClick={() => navigate(sec.path)}
                >
                  Explore Domain
                </Button>
              </div>
            </div>
          );
        })}
      </div>
    </motion.div>
  );
};
