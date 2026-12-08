import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { WorkspaceProvider } from '@/context/WorkspaceContext';
import { AppLayout } from '@/layouts/AppLayout';
import {
  DashboardPage,
  Pipeline3DPage,
  DataSourcesPage,
  DataIngestionPage,
  DatasetExplorerPage,
  DataProfilingPage,
  ETLPipelinePage,
  DataQualityPage,
  DataWarehousePage,
  BusinessAnalyticsPage,
  GeographicAnalyticsPage,
  SQLAnalyticsPage,
  KPIExplorerPage,
  CustomerAnalyticsPage,
  ProductAnalyticsPage,
  SalesAnalyticsPage,
  OperationalAnalyticsPage,
  PipelineMonitoringPage,
  ReportCenterPage,
  SettingsPage,
  PredictiveOverviewPage,
  SalesForecastingPage,
  BusinessAnomalyMonitorPage,
  ExplainableAIPage,
  MLModelManagementPage,
  AICopilotPage,
  AIInsightCenterPage,
  BusinessInvestigationCenterPage,
  AIReportCenterPage,
  AIDataDiscoveryPage,
  WelcomeLandingPage,
  MyDatasetsPage,
  RecentActivityPage,
  SavedAnalysesPage,
  SavedReportsWorkspacePage,
  AIConversationsWorkspacePage,
  AnalyticsRoadmapsWorkspacePage,
  ArchivedDatasetsPage,
} from '@/pages';

export function App() {
  return (
    <WorkspaceProvider>
      <BrowserRouter>
        <Routes>
        <Route path="/" element={<AppLayout />}>
          <Route index element={<DashboardPage />} />
          <Route path="welcome" element={<WelcomeLandingPage />} />
          <Route path="pipeline-3d" element={<Pipeline3DPage />} />
          <Route path="workspace/datasets" element={<MyDatasetsPage />} />
          <Route path="workspace/activity" element={<RecentActivityPage />} />
          <Route path="workspace/analyses" element={<SavedAnalysesPage />} />
          <Route path="workspace/reports" element={<SavedReportsWorkspacePage />} />
          <Route path="workspace/conversations" element={<AIConversationsWorkspacePage />} />
          <Route path="workspace/roadmaps" element={<AnalyticsRoadmapsWorkspacePage />} />
          <Route path="workspace/archived" element={<ArchivedDatasetsPage />} />
          <Route path="data-sources" element={<DataSourcesPage />} />
          <Route path="data-ingestion" element={<DataIngestionPage />} />
          <Route path="data-discovery" element={<AIDataDiscoveryPage />} />
          <Route path="dataset-explorer" element={<DatasetExplorerPage />} />
          <Route path="data-profiling" element={<DataProfilingPage />} />
          <Route path="etl-pipeline" element={<ETLPipelinePage />} />
          <Route path="data-quality" element={<DataQualityPage />} />
          <Route path="data-warehouse" element={<DataWarehousePage />} />
          <Route path="business-analytics" element={<BusinessAnalyticsPage />} />
          <Route path="geographic-analytics" element={<GeographicAnalyticsPage />} />
          <Route path="sql-analytics" element={<SQLAnalyticsPage />} />
          <Route path="kpi-explorer" element={<KPIExplorerPage />} />
          <Route path="customer-analytics" element={<CustomerAnalyticsPage />} />
          <Route path="product-analytics" element={<ProductAnalyticsPage />} />
          <Route path="sales-analytics" element={<SalesAnalyticsPage />} />
          <Route path="operational-analytics" element={<OperationalAnalyticsPage />} />
          <Route path="pipeline-monitoring" element={<PipelineMonitoringPage />} />
          <Route path="reports" element={<ReportCenterPage />} />
          <Route path="settings" element={<SettingsPage />} />
          <Route path="predictive-overview" element={<PredictiveOverviewPage />} />
          <Route path="sales-forecasting" element={<SalesForecastingPage />} />
          <Route path="anomaly-monitor" element={<BusinessAnomalyMonitorPage />} />
          <Route path="explainable-ai" element={<ExplainableAIPage />} />
          <Route path="ml-models" element={<MLModelManagementPage />} />
          <Route path="ai-copilot" element={<AICopilotPage />} />
          <Route path="ai-insights" element={<AIInsightCenterPage />} />
          <Route path="ai-investigations" element={<BusinessInvestigationCenterPage />} />
          <Route path="ai-reports" element={<AIReportCenterPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
    </WorkspaceProvider>
  );
}

export default App;
