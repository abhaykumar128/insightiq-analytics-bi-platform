import React, { createContext, useContext, useEffect, useState } from 'react';
import {
  aiService,
  type ConversationSummary,
  type CopilotResponse,
  type GeneratedAIReport,
  type GeneratedInsight,
} from '@/services/aiService';
import {
  mlService,
  type AnomalyInvestigation,
  type AnomalyRecord,
  type ForecastPayload,
  type GlobalShapFeature,
  type MLModelSummary,
  type MLMonitoringPayload,
} from '@/services/mlService';
import {
  workspaceService,
  type DiscoveryPayload,
  type WorkspaceActivityItem,
  type WorkspaceDataset,
  type WorkspaceInitPayload,
} from '@/services/workspaceService';

export interface ChatTurn {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  structured?: CopilotResponse;
  steps?: string[];
}

export type ExperienceLevel = 'beginner' | 'analyst' | 'data_scientist' | 'business' | 'advanced';

interface WorkspaceContextValue {
  // Authoritative Backend Workspace & Durable Datasets
  workspaceLoaded: boolean;
  workspaceDatasets: WorkspaceDataset[];
  archivedDatasets: WorkspaceDataset[];
  activeDatasetId: string; // 'olist-brazil' or persisted ds-... ID
  activeUploadedDataset: WorkspaceDataset | null;
  restoredDatasetMissing: boolean;
  dismissMissingDatasetNotice: () => void;
  selectActiveDataset: (datasetId: string) => Promise<void>;
  refreshWorkspace: () => Promise<void>;
  activeDiscovery: DiscoveryPayload | null;
  setActiveDiscovery: React.Dispatch<React.SetStateAction<DiscoveryPayload | null>>;
  activityLog: WorkspaceActivityItem[];
  roadmaps: WorkspaceInitPayload['roadmaps'];
  savedCharts: WorkspaceInitPayload['saved_charts'];
  savedAnalyses: WorkspaceInitPayload['saved_analyses'];
  seedSampleDataset: () => Promise<WorkspaceDataset | null>;

  // Onboarding, Tours, & Experience Level
  experienceLevel: ExperienceLevel;
  setExperienceLevel: (level: ExperienceLevel) => Promise<void>;
  isWelcomeOpen: boolean;
  setIsWelcomeOpen: (open: boolean) => void;
  completeWelcome: () => Promise<void>;
  isSidebarTourOpen: boolean;
  setIsSidebarTourOpen: (open: boolean) => void;
  completeSidebarTour: () => Promise<void>;
  activePageTourId: string | null;
  setActivePageTourId: (pageId: string | null) => void;
  completedPageTours: string[];
  markPageTourCompleted: (pageId: string) => Promise<void>;
  isGlossaryOpen: boolean;
  setIsGlossaryOpen: (open: boolean) => void;

  // Copilot State (survives tab changes & executes in background)
  conversations: ConversationSummary[];
  activeConvId: string | undefined;
  turns: ChatTurn[];
  copilotInput: string;
  setCopilotInput: (val: string) => void;
  isStreaming: boolean;
  liveSteps: string[];
  copilotError: string | null;
  loadConversations: () => Promise<void>;
  selectConversation: (convId: string) => Promise<void>;
  startNewConversation: () => void;
  deleteConversation: (convId: string) => Promise<void>;
  sendCopilotMessage: (questionOverride?: string) => Promise<void>;

  // Investigation Center State
  investigationQuestion: string;
  setInvestigationQuestion: (q: string) => void;
  investigationResult: CopilotResponse | null;
  isInvestigating: boolean;
  investigationError: string | null;
  runInvestigation: () => Promise<void>;

  // AI Insights & Reports Cache
  insights: GeneratedInsight[];
  setInsights: React.Dispatch<React.SetStateAction<GeneratedInsight[]>>;
  aiReports: GeneratedAIReport[];
  setAiReports: React.Dispatch<React.SetStateAction<GeneratedAIReport[]>>;
  activeAiReport: GeneratedAIReport | null;
  setActiveAiReport: React.Dispatch<React.SetStateAction<GeneratedAIReport | null>>;
  reportType: string;
  setReportType: (v: string) => void;
  reportCadence: string;
  setReportCadence: (v: string) => void;

  // ML Pages Persistent Filters & Caches
  forecastTargetMetric: 'revenue' | 'orders';
  setForecastTargetMetric: (v: 'revenue' | 'orders') => void;
  forecastHorizonDays: number;
  setForecastHorizonDays: (v: number) => void;
  forecastCategory: string;
  setForecastCategory: (v: string) => void;
  forecastRegion: string;
  setForecastRegion: (v: string) => void;
  forecastModelType: string;
  setForecastModelType: (v: string) => void;
  forecastCache: ForecastPayload | null;
  setForecastCache: React.Dispatch<React.SetStateAction<ForecastPayload | null>>;

  anomalySeverityFilter: string;
  setAnomalySeverityFilter: (v: string) => void;
  anomaliesCache: AnomalyRecord[];
  setAnomaliesCache: React.Dispatch<React.SetStateAction<AnomalyRecord[]>>;
  selectedAnomaly: AnomalyRecord | null;
  setSelectedAnomaly: React.Dispatch<React.SetStateAction<AnomalyRecord | null>>;
  anomalyInvestigation: AnomalyInvestigation | null;
  setAnomalyInvestigation: React.Dispatch<React.SetStateAction<AnomalyInvestigation | null>>;

  mlModelsCache: MLModelSummary[];
  setMlModelsCache: React.Dispatch<React.SetStateAction<MLModelSummary[]>>;
  mlMonitoringCache: MLMonitoringPayload | null;
  setMlMonitoringCache: React.Dispatch<React.SetStateAction<MLMonitoringPayload | null>>;
  globalShapCache: GlobalShapFeature[];
  setGlobalShapCache: React.Dispatch<React.SetStateAction<GlobalShapFeature[]>>;
  mlTrainingJobId: string | null;
  setMlTrainingJobId: React.Dispatch<React.SetStateAction<string | null>>;
  mlJobStatus: string | null;
  setMlJobStatus: React.Dispatch<React.SetStateAction<string | null>>;
}

const WorkspaceContext = createContext<WorkspaceContextValue | null>(null);

const COPILOT_STORAGE_KEY = 'ai_copilot_persisted_state_v1';
const PREF_LAST_DATASET_KEY = 'insightiq_last_dataset_id';

export const WorkspaceProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const initialCopilot = (() => {
    try {
      const raw = localStorage.getItem(COPILOT_STORAGE_KEY);
      if (raw) return JSON.parse(raw) as { activeConvId?: string; turns?: ChatTurn[]; input?: string };
    } catch {
      // ignore
    }
    return {};
  })();

  // Workspace & Datasets
  const [workspaceLoaded, setWorkspaceLoaded] = useState(false);
  const [workspaceDatasets, setWorkspaceDatasets] = useState<WorkspaceDataset[]>([]);
  const [archivedDatasets, setArchivedDatasets] = useState<WorkspaceDataset[]>([]);
  const [activeDatasetId, setActiveDatasetId] = useState<string>(
    () => localStorage.getItem(PREF_LAST_DATASET_KEY) || 'olist-brazil'
  );
  const [restoredDatasetMissing, setRestoredDatasetMissing] = useState(false);
  const [activeDiscovery, setActiveDiscovery] = useState<DiscoveryPayload | null>(null);
  const [activityLog, setActivityLog] = useState<WorkspaceActivityItem[]>([]);
  const [roadmaps, setRoadmaps] = useState<WorkspaceInitPayload['roadmaps']>([]);
  const [savedCharts, setSavedCharts] = useState<WorkspaceInitPayload['saved_charts']>([]);
  const [savedAnalyses, setSavedAnalyses] = useState<WorkspaceInitPayload['saved_analyses']>([]);

  // Onboarding
  const [experienceLevel, setExperienceLevelState] = useState<ExperienceLevel>('beginner');
  const [isWelcomeOpen, setIsWelcomeOpen] = useState(false);
  const [isSidebarTourOpen, setIsSidebarTourOpen] = useState(false);
  const [activePageTourId, setActivePageTourId] = useState<string | null>(null);
  const [completedPageTours, setCompletedPageTours] = useState<string[]>([]);
  const [isGlossaryOpen, setIsGlossaryOpen] = useState(false);

  // Copilot
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | undefined>(initialCopilot.activeConvId);
  const [turns, setTurns] = useState<ChatTurn[]>(initialCopilot.turns || []);
  const [copilotInput, setCopilotInput] = useState<string>(initialCopilot.input || '');
  const [isStreaming, setIsStreaming] = useState<boolean>(false);
  const [liveSteps, setLiveSteps] = useState<string[]>([]);
  const [copilotError, setCopilotError] = useState<string | null>(null);

  // Investigation
  const [investigationQuestion, setInvestigationQuestion] = useState<string>(
    'Why did revenue change in recent periods, which categories moved most, and what is forecasted next?'
  );
  const [investigationResult, setInvestigationResult] = useState<CopilotResponse | null>(null);
  const [isInvestigating, setIsInvestigating] = useState<boolean>(false);
  const [investigationError, setInvestigationError] = useState<string | null>(null);

  // Insights & Reports
  const [insights, setInsights] = useState<GeneratedInsight[]>([]);
  const [aiReports, setAiReports] = useState<GeneratedAIReport[]>([]);
  const [activeAiReport, setActiveAiReport] = useState<GeneratedAIReport | null>(null);
  const [reportType, setReportType] = useState<string>('executive');
  const [reportCadence, setReportCadence] = useState<string>('monthly');

  // ML Caches
  const [forecastTargetMetric, setForecastTargetMetric] = useState<'revenue' | 'orders'>('revenue');
  const [forecastHorizonDays, setForecastHorizonDays] = useState<number>(30);
  const [forecastCategory, setForecastCategory] = useState<string>('ALL');
  const [forecastRegion, setForecastRegion] = useState<string>('ALL');
  const [forecastModelType, setForecastModelType] = useState<string>('auto');
  const [forecastCache, setForecastCache] = useState<ForecastPayload | null>(null);
  const [anomalySeverityFilter, setAnomalySeverityFilter] = useState<string>('ALL');
  const [anomaliesCache, setAnomaliesCache] = useState<AnomalyRecord[]>([]);
  const [selectedAnomaly, setSelectedAnomaly] = useState<AnomalyRecord | null>(null);
  const [anomalyInvestigation, setAnomalyInvestigation] = useState<AnomalyInvestigation | null>(null);
  const [mlModelsCache, setMlModelsCache] = useState<MLModelSummary[]>([]);
  const [mlMonitoringCache, setMlMonitoringCache] = useState<MLMonitoringPayload | null>(null);
  const [globalShapCache, setGlobalShapCache] = useState<GlobalShapFeature[]>([]);
  const [mlTrainingJobId, setMlTrainingJobId] = useState<string | null>(null);
  const [mlJobStatus, setMlJobStatus] = useState<string | null>(null);

  const refreshWorkspace = async () => {
    const res = await workspaceService.initWorkspace();
    if (res.ok && res.data) {
      const w = res.data;
      setWorkspaceDatasets(w.datasets || []);
      setArchivedDatasets(w.archived_datasets || []);
      setActivityLog(w.activity || []);
      setRoadmaps(w.roadmaps || []);
      setSavedCharts(w.saved_charts || []);
      setSavedAnalyses(w.saved_analyses || []);
      setExperienceLevelState((w.preferences?.experience_level as ExperienceLevel) || 'beginner');
      setCompletedPageTours(w.onboarding?.completed_page_tours || []);

      if (w.restored_dataset_missing) {
        setRestoredDatasetMissing(true);
      }

      // Auto-restore active dataset from backend preference if available
      if (w.active_dataset_id && activeDatasetId === 'olist-brazil') {
        setActiveDatasetId(w.active_dataset_id);
        localStorage.setItem(PREF_LAST_DATASET_KEY, w.active_dataset_id);
      } else if (w.datasets.length === 0 && activeDatasetId !== 'olist-brazil') {
        setActiveDatasetId('olist-brazil');
      }

      if (!w.onboarding?.welcome_completed && w.datasets.length === 0) {
        setIsWelcomeOpen(true);
      }
      setWorkspaceLoaded(true);
    } else {
      setWorkspaceLoaded(true);
    }
  };

  useEffect(() => {
    refreshWorkspace();
  }, []);

  // Load discovery whenever activeDatasetId points to an uploaded workspace dataset
  useEffect(() => {
    if (!activeDatasetId || activeDatasetId === 'olist-brazil') {
      setActiveDiscovery(null);
      return;
    }
    workspaceService.getDiscovery(activeDatasetId).then((res) => {
      if (res.ok && res.data) {
        setActiveDiscovery(res.data);
      }
    });
  }, [activeDatasetId]);

  useEffect(() => {
    try {
      localStorage.setItem(
        COPILOT_STORAGE_KEY,
        JSON.stringify({ activeConvId, turns: turns.slice(-20), input: copilotInput })
      );
    } catch {
      // ignore
    }
  }, [activeConvId, turns, copilotInput]);

  const activeUploadedDataset = workspaceDatasets.find((d) => d.dataset_id === activeDatasetId) || null;

  const selectActiveDataset = async (datasetId: string) => {
    setActiveDatasetId(datasetId);
    setRestoredDatasetMissing(false);
    localStorage.setItem(PREF_LAST_DATASET_KEY, datasetId);
    await workspaceService.updatePreferences({
      last_active_dataset_id: datasetId === 'olist-brazil' ? null : datasetId,
    });
  };

  const setExperienceLevel = async (level: ExperienceLevel) => {
    setExperienceLevelState(level);
    await workspaceService.updatePreferences({ experience_level: level });
  };

  const completeWelcome = async () => {
    setIsWelcomeOpen(false);
    await workspaceService.updateOnboarding({ welcome_completed: true });
  };

  const completeSidebarTour = async () => {
    setIsSidebarTourOpen(false);
    await workspaceService.updateOnboarding({ sidebar_tour_completed: true, welcome_completed: true });
  };

  const markPageTourCompleted = async (pageId: string) => {
    const next = Array.from(new Set([...completedPageTours, pageId]));
    setCompletedPageTours(next);
    setActivePageTourId(null);
    await workspaceService.updateOnboarding({ completed_page_tours: next });
  };

  const seedSampleDataset = async (): Promise<WorkspaceDataset | null> => {
    const res = await workspaceService.seedSampleWorkspace();
    if (res.ok && res.data?.dataset) {
      await refreshWorkspace();
      await selectActiveDataset(res.data.dataset.dataset_id);
      return res.data.dataset;
    }
    return null;
  };

  const loadConversations = async () => {
    const res = await aiService.listConversations();
    if (res.success && res.data) setConversations(res.data);
  };

  const selectConversation = async (convId: string) => {
    setActiveConvId(convId);
    setCopilotError(null);
    const res = await aiService.getConversation(convId);
    if (res.success && res.data) {
      setTurns(
        res.data.messages.map((m) => ({
          id: m.message_id,
          role: m.role,
          content: m.content,
          structured: m.structured_response,
          steps: m.execution_steps,
        }))
      );
    }
  };

  const startNewConversation = () => {
    setActiveConvId(undefined);
    setTurns([]);
    setCopilotError(null);
  };

  const deleteConversation = async (convId: string) => {
    await aiService.deleteConversation(convId);
    if (activeConvId === convId) {
      setActiveConvId(undefined);
      setTurns([]);
    }
    await loadConversations();
  };

  const sendCopilotMessage = async (questionOverride?: string) => {
    const q = (questionOverride ?? copilotInput).trim();
    if (!q || isStreaming) return;

    setCopilotInput('');
    setCopilotError(null);
    setLiveSteps([]);
    setIsStreaming(true);

    const userTurn: ChatTurn = { id: `u-${Date.now()}`, role: 'user', content: q };
    setTurns((prev) => [...prev, userTurn]);

    try {
      await aiService.streamChat(
        q,
        activeConvId,
        (step) => setLiveSteps((prev) => [...prev, step]),
        (payload) => {
          setActiveConvId(payload.conversation_id);
          setTurns((prev) => [
            ...prev,
            {
              id: `a-${Date.now()}`,
              role: 'assistant',
              content: payload.answer,
              structured: payload,
              steps: payload.execution_steps,
            },
          ]);
          loadConversations();
        },
        activeDatasetId
      );
    } catch (err) {
      setCopilotError(err instanceof Error ? err.message : 'AI Copilot request failed.');
    } finally {
      setIsStreaming(false);
      setLiveSteps([]);
    }
  };

  const runInvestigation = async () => {
    if (!investigationQuestion.trim() || isInvestigating) return;
    setIsInvestigating(true);
    setInvestigationError(null);
    try {
      const res = await aiService.investigate(investigationQuestion);
      if (res.success && res.data) setInvestigationResult(res.data);
      else setInvestigationError(res.message || 'Investigation failed.');
    } catch (err) {
      setInvestigationError(err instanceof Error ? err.message : 'Investigation failed.');
    } finally {
      setIsInvestigating(false);
    }
  };

  return (
    <WorkspaceContext.Provider
      value={{
        workspaceLoaded,
        workspaceDatasets,
        archivedDatasets,
        activeDatasetId,
        activeUploadedDataset,
        restoredDatasetMissing,
        dismissMissingDatasetNotice: () => setRestoredDatasetMissing(false),
        selectActiveDataset,
        refreshWorkspace,
        activeDiscovery,
        setActiveDiscovery,
        activityLog,
        roadmaps,
        savedCharts,
        savedAnalyses,
        seedSampleDataset,
        experienceLevel,
        setExperienceLevel,
        isWelcomeOpen,
        setIsWelcomeOpen,
        completeWelcome,
        isSidebarTourOpen,
        setIsSidebarTourOpen,
        completeSidebarTour,
        activePageTourId,
        setActivePageTourId,
        completedPageTours,
        markPageTourCompleted,
        isGlossaryOpen,
        setIsGlossaryOpen,
        conversations,
        activeConvId,
        turns,
        copilotInput,
        setCopilotInput,
        isStreaming,
        liveSteps,
        copilotError,
        loadConversations,
        selectConversation,
        startNewConversation,
        deleteConversation,
        sendCopilotMessage,
        investigationQuestion,
        setInvestigationQuestion,
        investigationResult,
        isInvestigating,
        investigationError,
        runInvestigation,
        insights,
        setInsights,
        aiReports,
        setAiReports,
        activeAiReport,
        setActiveAiReport,
        reportType,
        setReportType,
        reportCadence,
        setReportCadence,
        forecastTargetMetric,
        setForecastTargetMetric,
        forecastHorizonDays,
        setForecastHorizonDays,
        forecastCategory,
        setForecastCategory,
        forecastRegion,
        setForecastRegion,
        forecastModelType,
        setForecastModelType,
        forecastCache,
        setForecastCache,
        anomalySeverityFilter,
        setAnomalySeverityFilter,
        anomaliesCache,
        setAnomaliesCache,
        selectedAnomaly,
        setSelectedAnomaly,
        anomalyInvestigation,
        setAnomalyInvestigation,
        mlModelsCache,
        setMlModelsCache,
        mlMonitoringCache,
        setMlMonitoringCache,
        globalShapCache,
        setGlobalShapCache,
        mlTrainingJobId,
        setMlTrainingJobId,
        mlJobStatus,
        setMlJobStatus,
      }}
    >
      {children}
    </WorkspaceContext.Provider>
  );
};

export function useWorkspace(): WorkspaceContextValue {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) throw new Error('useWorkspace must be used inside WorkspaceProvider');
  return ctx;
}
