export interface DashboardKPIs {
  totalRevenue: number;
  totalOrders: number;
  averageOrderValue: number;
  totalCustomers: number;
  lateDeliveryRate: number;
  averageReviewScore: number;
  revenueChange: number;
  ordersChange: number;
  aovChange: number;
  customersChange: number;
  lateDeliveryChange: number;
  reviewScoreChange: number;
}

export interface RevenueTimeseriesPoint {
  date: string;
  revenue: number;
  orders: number;
  target?: number;
}

export interface CategoryPerformancePoint {
  category: string;
  displayName: string;
  revenue: number;
  orders: number;
  percentage: number;
}

export interface GeoDistributionPoint {
  state: string;
  stateName: string;
  revenue: number;
  orders: number;
  share: number;
}

export interface PaymentDistributionPoint {
  type: string;
  value: number;
  count: number;
  percentage: number;
}

export interface OrderStatusPoint {
  status: string;
  count: number;
  percentage: number;
  color: string;
}

export interface DashboardData {
  kpis: DashboardKPIs;
  revenueOverTime: RevenueTimeseriesPoint[];
  topCategories: CategoryPerformancePoint[];
  geoDistribution: GeoDistributionPoint[];
  paymentDistribution: PaymentDistributionPoint[];
  orderStatusDistribution: OrderStatusPoint[];
  lastUpdated: string;
}

// Deterministic Olist Brazilian E-Commerce dataset metrics
const BASE_DASHBOARD_DATA: DashboardData = {
  kpis: {
    totalRevenue: 15422461.77,
    totalOrders: 99441,
    averageOrderValue: 154.10,
    totalCustomers: 96096,
    lateDeliveryRate: 7.9,
    averageReviewScore: 4.09,
    revenueChange: 12.4,
    ordersChange: 8.2,
    aovChange: -1.8,
    customersChange: 9.1,
    lateDeliveryChange: -1.2,
    reviewScoreChange: 0.4,
  },
  revenueOverTime: [
    { date: '2017-01', revenue: 120712, orders: 800, target: 110000 },
    { date: '2017-02', revenue: 247303, orders: 1650, target: 220000 },
    { date: '2017-03', revenue: 374344, orders: 2540, target: 350000 },
    { date: '2017-04', revenue: 359877, orders: 2300, target: 370000 },
    { date: '2017-05', revenue: 506071, orders: 3540, target: 480000 },
    { date: '2017-06', revenue: 433602, orders: 3130, target: 450000 },
    { date: '2017-07', revenue: 491269, orders: 3870, target: 500000 },
    { date: '2017-08', revenue: 567082, orders: 4180, target: 530000 },
    { date: '2017-09', revenue: 627730, orders: 4150, target: 590000 },
    { date: '2017-10', revenue: 664653, orders: 4470, target: 630000 },
    { date: '2017-11', revenue: 1194882, orders: 7280, target: 950000 },
    { date: '2017-12', revenue: 742562, orders: 5510, target: 800000 },
    { date: '2018-01', revenue: 950033, orders: 7060, target: 880000 },
    { date: '2018-02', revenue: 844178, orders: 6550, target: 820000 },
    { date: '2018-03', revenue: 983213, orders: 7010, target: 920000 },
    { date: '2018-04', revenue: 996644, orders: 6820, target: 950000 },
    { date: '2018-05', revenue: 996518, orders: 6740, target: 970000 },
    { date: '2018-06', revenue: 865124, orders: 6090, target: 900000 },
    { date: '2018-07', revenue: 895507, orders: 6150, target: 910000 },
    { date: '2018-08', revenue: 837680, orders: 6350, target: 890000 },
  ],
  topCategories: [
    { category: 'beleza_saude', displayName: 'Health & Beauty', revenue: 1258681, orders: 9670, percentage: 14.1 },
    { category: 'relogios_presentes', displayName: 'Watches & Gifts', revenue: 1205005, orders: 5624, percentage: 13.5 },
    { category: 'cama_mesa_banho', displayName: 'Bed Bath & Table', revenue: 1036988, orders: 11115, percentage: 11.6 },
    { category: 'esporte_lazer', displayName: 'Sports & Leisure', revenue: 988048, orders: 8641, percentage: 11.0 },
    { category: 'informatica_acessorios', displayName: 'Computers & Accessories', revenue: 911954, orders: 7827, percentage: 10.2 },
    { category: 'moveis_decoracao', displayName: 'Furniture & Decor', revenue: 729762, orders: 8334, percentage: 8.2 },
    { category: 'utilidades_domesticas', displayName: 'Housewares', revenue: 632248, orders: 6964, percentage: 7.1 },
  ],
  geoDistribution: [
    { state: 'SP', stateName: 'São Paulo', revenue: 5818987, orders: 41746, share: 42.0 },
    { state: 'RJ', stateName: 'Rio de Janeiro', revenue: 1824095, orders: 12852, share: 13.2 },
    { state: 'MG', stateName: 'Minas Gerais', revenue: 1595311, orders: 11635, share: 11.5 },
    { state: 'RS', stateName: 'Rio Grande do Sul', revenue: 770534, orders: 5466, share: 5.6 },
    { state: 'PR', stateName: 'Paraná', revenue: 683252, orders: 5045, share: 4.9 },
    { state: 'BA', stateName: 'Bahia', revenue: 505613, orders: 3380, share: 3.6 },
    { state: 'SC', stateName: 'Santa Catarina', revenue: 505345, orders: 3637, share: 3.6 },
  ],
  paymentDistribution: [
    { type: 'Credit Card', value: 12542049, count: 76795, percentage: 73.9 },
    { type: 'Boleto (Bank Slip)', value: 2869361, count: 19784, percentage: 19.0 },
    { type: 'Voucher', value: 379436, count: 5775, percentage: 5.6 },
    { type: 'Debit Card', value: 217983, count: 1529, percentage: 1.5 },
  ],
  orderStatusDistribution: [
    { status: 'Delivered', count: 96478, percentage: 97.02, color: '#10b981' },
    { status: 'Shipped', count: 1107, percentage: 1.11, color: '#3b82f6' },
    { status: 'Canceled', count: 625, percentage: 0.63, color: '#f43f5e' },
    { status: 'Unavailable', count: 609, percentage: 0.61, color: '#f59e0b' },
    { status: 'Invoiced / Processing', count: 622, percentage: 0.63, color: '#8b5cf6' },
  ],
  lastUpdated: new Date().toISOString(),
};

export class DashboardService {
  /**
   * Fetches dashboard data with simulated delay or live API integration
   */
  async getDashboardData(dateRange = 'all'): Promise<DashboardData> {
    try {
      // Attempt live API fetch if backend is alive
      const response = await fetch(`/api/v1/analytics/overview?range=${dateRange}`);
      if (response.ok) {
        const liveData = await response.json();
        if (liveData && liveData.kpis) {
          return {
            ...BASE_DASHBOARD_DATA,
            ...liveData,
            lastUpdated: new Date().toISOString(),
          };
        }
      }
    } catch {
      // Backend not running, proceed to fallback
    }

    // Return deterministic mock data with realistic filter adjustments across all charts and KPIs
    await new Promise((resolve) => setTimeout(resolve, 200));

    if (dateRange === '30d') {
      const scale = 0.0543; // ~5.4% of total (1 month)
      return {
        kpis: {
          totalRevenue: 837680.0,
          totalOrders: 6350,
          averageOrderValue: 131.92,
          totalCustomers: 6110,
          lateDeliveryRate: 4.9,
          averageReviewScore: 4.28,
          revenueChange: 6.2,
          ordersChange: 4.1,
          aovChange: 2.1,
          customersChange: 5.3,
          lateDeliveryChange: -0.8,
          reviewScoreChange: 0.12,
        },
        revenueOverTime: [
          { date: '2018-08-01', revenue: 198420, orders: 1510, target: 190000 },
          { date: '2018-08-10', revenue: 215300, orders: 1640, target: 210000 },
          { date: '2018-08-20', revenue: 209800, orders: 1580, target: 205000 },
          { date: '2018-08-29', revenue: 214160, orders: 1620, target: 205000 },
        ],
        topCategories: BASE_DASHBOARD_DATA.topCategories.map((c) => ({
          ...c,
          revenue: Math.round(c.revenue * scale),
          orders: Math.round(c.orders * scale),
        })),
        geoDistribution: BASE_DASHBOARD_DATA.geoDistribution.map((g) => ({
          ...g,
          revenue: Math.round(g.revenue * scale),
          orders: Math.round(g.orders * scale),
        })),
        paymentDistribution: BASE_DASHBOARD_DATA.paymentDistribution.map((p) => ({
          ...p,
          value: Math.round(p.value * scale),
          count: Math.round(p.count * scale),
        })),
        orderStatusDistribution: BASE_DASHBOARD_DATA.orderStatusDistribution.map((s) => ({
          ...s,
          count: Math.round(s.count * scale),
        })),
        lastUpdated: new Date().toISOString(),
      };
    }

    if (dateRange === '90d') {
      const scale = 0.1685; // ~16.8% of total (3 months: June, July, August 2018)
      return {
        kpis: {
          totalRevenue: 2598311.0,
          totalOrders: 18590,
          averageOrderValue: 139.77,
          totalCustomers: 17920,
          lateDeliveryRate: 5.4,
          averageReviewScore: 4.21,
          revenueChange: 8.5,
          ordersChange: 5.7,
          aovChange: 2.6,
          customersChange: 6.9,
          lateDeliveryChange: -1.1,
          reviewScoreChange: 0.18,
        },
        revenueOverTime: BASE_DASHBOARD_DATA.revenueOverTime.slice(-3),
        topCategories: BASE_DASHBOARD_DATA.topCategories.map((c) => ({
          ...c,
          revenue: Math.round(c.revenue * scale),
          orders: Math.round(c.orders * scale),
        })),
        geoDistribution: BASE_DASHBOARD_DATA.geoDistribution.map((g) => ({
          ...g,
          revenue: Math.round(g.revenue * scale),
          orders: Math.round(g.orders * scale),
        })),
        paymentDistribution: BASE_DASHBOARD_DATA.paymentDistribution.map((p) => ({
          ...p,
          value: Math.round(p.value * scale),
          count: Math.round(p.count * scale),
        })),
        orderStatusDistribution: BASE_DASHBOARD_DATA.orderStatusDistribution.map((s) => ({
          ...s,
          count: Math.round(s.count * scale),
        })),
        lastUpdated: new Date().toISOString(),
      };
    }

    if (dateRange === 'ytd') {
      const scale = 0.4778; // ~47.8% of total (8 months: 2018-01 to 2018-08)
      return {
        kpis: {
          totalRevenue: 7369897.0,
          totalOrders: 46720,
          averageOrderValue: 157.75,
          totalCustomers: 44800,
          lateDeliveryRate: 6.8,
          averageReviewScore: 4.14,
          revenueChange: 14.2,
          ordersChange: 10.4,
          aovChange: 3.4,
          customersChange: 11.2,
          lateDeliveryChange: -1.4,
          reviewScoreChange: 0.25,
        },
        revenueOverTime: BASE_DASHBOARD_DATA.revenueOverTime.slice(-8),
        topCategories: BASE_DASHBOARD_DATA.topCategories.map((c) => ({
          ...c,
          revenue: Math.round(c.revenue * scale),
          orders: Math.round(c.orders * scale),
        })),
        geoDistribution: BASE_DASHBOARD_DATA.geoDistribution.map((g) => ({
          ...g,
          revenue: Math.round(g.revenue * scale),
          orders: Math.round(g.orders * scale),
        })),
        paymentDistribution: BASE_DASHBOARD_DATA.paymentDistribution.map((p) => ({
          ...p,
          value: Math.round(p.value * scale),
          count: Math.round(p.count * scale),
        })),
        orderStatusDistribution: BASE_DASHBOARD_DATA.orderStatusDistribution.map((s) => ({
          ...s,
          count: Math.round(s.count * scale),
        })),
        lastUpdated: new Date().toISOString(),
      };
    }

    return {
      ...BASE_DASHBOARD_DATA,
      lastUpdated: new Date().toISOString(),
    };
  }
}

export const dashboardService = new DashboardService();
