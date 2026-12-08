export interface WorkspaceDataset {
  dataset_id: string;
  workspace_id: string;
  owner_id: string;
  original_filename: string;
  stored_file_ref: string;
  file_format: string;
  file_classification: 'structured_tabular' | 'semi_structured' | 'unstructured_text' | 'mixed_document' | 'unsupported' | string;
  file_size_bytes: number;
  size_formatted: string;
  checksum_sha256: string;
  dataset_name: string;
  dataset_description: string;
  row_count: number;
  column_count: number;
  sheet_names: string[];
  selected_sheet: string | null;
  detected_domain: string;
  domain_confidence: number;
  processing_status: string;
  data_quality_score: number | null;
  dataset_version: number;
  parent_dataset_id: string | null;
  ai_analysis_status: string;
  is_archived: boolean;
  is_sample: boolean;
  exists_on_disk: boolean;
  upload_timestamp: string;
  last_accessed_timestamp: string;
  updated_at: string;
}

export interface DiscoveryPayload {
  dataset: WorkspaceDataset;
  discovery: {
    profile: Record<string, any>;
    domain_analysis: { detected_domain: string; confidence: number; evidence: string[] };
    semantic_columns: Array<{
      column_name: string;
      dtype: string;
      semantic_role: string;
      confidence: number;
      explanation: string;
      is_ambiguous: boolean;
      missing_count: number;
      missing_pct: number;
      unique_count: number;
      sample_values: string[];
      stats: Record<string, any>;
    }>;
    capabilities: Record<string, any>;
    use_cases: Array<{
      use_case_id: string;
      name: string;
      simple_explanation: string;
      business_problem_solved: string;
      required_columns: string[];
      available_columns: string[];
      missing_requirements: string[];
      recommended_method: string;
      recommended_chart: string;
      suitable_algorithm?: string | null;
      expected_output: string;
      relevant_page: string;
      difficulty_level: string;
      readiness_status: string;
    }>;
    roadmap_steps: RoadmapStep[];
    chart_recommendations: Array<{
      chart_id: string;
      title: string;
      chart_type: string;
      why_suitable: string;
      question_answered: string;
      columns_used: string[];
      what_to_look_for: string;
      limitations: string;
      chart_spec: Record<string, any>;
    }>;
    ml_recommendations: Array<{
      task_family: string;
      model_names: string[];
      what_it_does: string;
      why_suitable: string;
      required_features: string[];
      candidate_target?: string | null;
      target_required: boolean;
      readiness_status: string;
      limitations: string;
      evaluation_metrics: string[];
      expected_output: string;
    }>;
    suggested_questions: string[];
    document_analysis?: Record<string, any> | null;
    ai_summary: Record<string, any>;
  };
  roadmap: {
    roadmap_id: string;
    dataset_id: string;
    steps: RoadmapStep[];
    current_step_number: number;
    completion_pct: number;
    updated_at: string;
  } | null;
}

export interface RoadmapStep {
  step_number: number;
  title: string;
  purpose: string;
  simple_explanation: string;
  required_data: string;
  recommended_action: string;
  destination_page: string;
  expected_output: string;
  status: 'pending' | 'in_progress' | 'completed' | 'skipped';
  optional: boolean;
  prerequisites: number[];
  help_tip: string;
}

export interface WorkspaceActivityItem {
  activity_id: string;
  dataset_id?: string;
  event_type: string;
  title: string;
  description: string;
  created_at: string;
}

export interface WorkspaceInitPayload {
  workspace_id: string;
  owner_id: string;
  datasets: WorkspaceDataset[];
  archived_datasets: WorkspaceDataset[];
  active_dataset_id: string | null;
  restored_dataset_missing: boolean;
  preferences: {
    experience_level: 'beginner' | 'analyst' | 'data_scientist' | 'business' | 'advanced';
    last_active_dataset_id: string | null;
    external_ai_enabled: boolean;
  };
  onboarding: {
    welcome_completed: boolean;
    sidebar_tour_completed: boolean;
    completed_page_tours: string[];
  };
  activity: WorkspaceActivityItem[];
  roadmaps: Array<{
    roadmap_id: string;
    dataset_id: string;
    dataset_name: string;
    detected_domain: string;
    steps: RoadmapStep[];
    current_step_number: number;
    completion_pct: number;
    updated_at: string;
  }>;
  saved_charts: Array<{
    chart_id: string;
    dataset_id?: string;
    title: string;
    chart_spec: Record<string, any>;
    created_at: string;
  }>;
  saved_analyses: Array<{
    analysis_id: string;
    dataset_id?: string;
    title: string;
    analysis_type: string;
    payload: Record<string, any>;
    created_at: string;
  }>;
}

export function getActorHeaders(): Record<string, string> {
  const userId = localStorage.getItem('insightiq_user_id') || 'default_analyst';
  const workspaceId = localStorage.getItem('insightiq_workspace_id') || 'default_workspace';
  return {
    'X-User-Id': userId,
    'X-Workspace-Id': workspaceId,
  };
}

async function wsFetch<T>(path: string, options: RequestInit = {}): Promise<{ ok: boolean; data: T | null; error?: string }> {
  try {
    const res = await fetch(`/api/v1${path}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...getActorHeaders(),
        ...(options.headers || {}),
      },
    });
    if (!res.ok) {
      let msg = `HTTP ${res.status}`;
      try {
        const body = await res.json();
        msg = body.detail || body.message || msg;
      } catch {
        // ignore
      }
      return { ok: false, data: null, error: msg };
    }
    const data = (await res.json()) as T;
    return { ok: true, data };
  } catch (err) {
    return { ok: false, data: null, error: err instanceof Error ? err.message : 'Network error' };
  }
}

export const workspaceService = {
  initWorkspace: () => wsFetch<WorkspaceInitPayload>('/workspace/init'),

  updatePreferences: (patch: { experience_level?: string; last_active_dataset_id?: string | null; external_ai_enabled?: boolean }) =>
    wsFetch('/workspace/preferences', { method: 'PUT', body: JSON.stringify(patch) }),

  updateOnboarding: (patch: { welcome_completed?: boolean; sidebar_tour_completed?: boolean; completed_page_tours?: string[] }) =>
    wsFetch('/workspace/onboarding', { method: 'PUT', body: JSON.stringify(patch) }),

  seedSampleWorkspace: () =>
    wsFetch<{ dataset: WorkspaceDataset; already_exists: boolean }>('/workspace/sample-seed', { method: 'POST' }),

  saveChart: (datasetId: string | null, title: string, chartSpec: Record<string, any>) =>
    wsFetch('/workspace/saved-charts', {
      method: 'POST',
      body: JSON.stringify({ dataset_id: datasetId, title, chart_spec: chartSpec }),
    }),

  saveAnalysis: (datasetId: string | null, title: string, analysisType: string, payload: Record<string, any>) =>
    wsFetch('/workspace/saved-analyses', {
      method: 'POST',
      body: JSON.stringify({ dataset_id: datasetId, title, analysis_type: analysisType, payload }),
    }),

  async uploadFile(
    file: File,
    opts?: { conflictStrategy?: 'prompt' | 'new_copy' | 'new_version'; datasetName?: string; selectedSheet?: string }
  ): Promise<{ ok: boolean; data: any; error?: string }> {
    const form = new FormData();
    form.append('file', file);
    const qs = new URLSearchParams();
    if (opts?.conflictStrategy) qs.set('conflict_strategy', opts.conflictStrategy);
    if (opts?.datasetName) qs.set('dataset_name', opts.datasetName);
    if (opts?.selectedSheet) qs.set('selected_sheet', opts.selectedSheet);
    try {
      const res = await fetch(`/api/v1/datasets/upload?${qs.toString()}`, {
        method: 'POST',
        headers: getActorHeaders(),
        body: form,
      });
      const body = await res.json();
      if (!res.ok) {
        return { ok: false, data: null, error: body.detail || body.message || `Upload failed (${res.status})` };
      }
      return { ok: true, data: body };
    } catch (err) {
      return { ok: false, data: null, error: err instanceof Error ? err.message : 'Upload failed' };
    }
  },

  listDatasets: (onlyArchived = false) =>
    wsFetch<WorkspaceDataset[]>(`/datasets?only_archived=${onlyArchived}`),

  getPreview: (datasetId: string, limit = 25) =>
    wsFetch<{ dataset_id: string; columns: string[]; total_preview_rows: number; rows: Record<string, unknown>[]; sheet_names?: string[]; selected_sheet?: string }>(`/datasets/${datasetId}/preview?limit=${limit}`),

  getDiscovery: (datasetId: string) => wsFetch<DiscoveryPayload>(`/datasets/${datasetId}/discovery`),

  runDiscovery: (datasetId: string) => wsFetch<DiscoveryPayload>(`/datasets/${datasetId}/discover`, { method: 'POST' }),

  getHistory: (datasetId: string) => wsFetch<Array<{ history_id: string; event_type: string; status: string; created_at: string }>>(`/datasets/${datasetId}/history`),

  patchDataset: (datasetId: string, patch: { dataset_name?: string; dataset_description?: string; selected_sheet?: string; detected_domain?: string }) =>
    wsFetch<WorkspaceDataset>(`/datasets/${datasetId}`, { method: 'PATCH', body: JSON.stringify(patch) }),

  reprocessDataset: (datasetId: string) => wsFetch<WorkspaceDataset>(`/datasets/${datasetId}/reprocess`, { method: 'POST' }),

  archiveDataset: (datasetId: string) => wsFetch<WorkspaceDataset>(`/datasets/${datasetId}/archive`, { method: 'POST' }),

  restoreDataset: (datasetId: string) => wsFetch<WorkspaceDataset>(`/datasets/${datasetId}/restore`, { method: 'POST' }),

  deleteDataset: (datasetId: string) => wsFetch(`/datasets/${datasetId}`, { method: 'DELETE' }),

  updateRoadmapStep: (datasetId: string, stepNumber: number, status: string) =>
    wsFetch(`/datasets/${datasetId}/roadmap/steps/${stepNumber}`, { method: 'PATCH', body: JSON.stringify({ status }) }),

  getDownloadUrl: (datasetId: string) => `/api/v1/datasets/${datasetId}/download`,
};
