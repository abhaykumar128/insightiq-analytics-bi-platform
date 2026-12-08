import { api } from './api';

export interface ChartSpecification {
  chart_type: 'line' | 'bar' | 'area' | 'pie' | 'scatter' | 'kpi' | 'table' | 'forecast' | 'anomaly_timeline';
  title: string;
  x_key: string;
  y_keys: string[];
  unit?: string;
  data: Array<Record<string, string | number | null>>;
}

export interface CopilotRecommendation {
  recommendation_id: string;
  business_problem: string;
  supporting_evidence: string;
  recommended_action: string;
  priority: 'Low' | 'Medium' | 'High' | 'Urgent';
  expected_qualitative_benefit: string;
  uncertainty_limitation: string;
  status: string;
}

export interface CopilotResponse {
  conversation_id: string;
  answer: string;
  summary: string;
  key_findings: string[];
  supporting_metrics: Array<{ label: string; value: string; delta?: string }>;
  chart_specification: ChartSpecification | null;
  recommendations: CopilotRecommendation[];
  data_sources: string[];
  limitations: string[];
  follow_up_questions: string[];
  execution_steps: string[];
  validated_sql: string | null;
  query_results?: Array<Record<string, unknown>>;
  latency_ms?: number;
  intent?: string;
  blocked?: boolean;
}

export interface ConversationSummary {
  conversation_id: string;
  title: string;
  summary: string;
  message_count: number;
  updated_at: string;
}

export interface GeneratedInsight {
  insight_id: string;
  insight_category: string;
  business_metric: string;
  title: string;
  summary: string;
  severity: 'Low' | 'Medium' | 'High' | 'Critical';
  supporting_data: Record<string, unknown>;
  source_reference: string;
  recommended_investigation: string;
  review_status: 'new' | 'reviewed' | 'dismissed';
  generated_at: string;
}

export interface GeneratedAIReport {
  report_id: string;
  report_type: string;
  cadence: string;
  title: string;
  generated_at: string;
  report_payload: {
    executive_summary: string;
    key_business_metrics: Record<string, number>;
    category_movers: Array<{ category: string; current_revenue: number; previous_revenue: number; pct_change: number }>;
    forecasted_trends: Record<string, unknown>;
    detected_anomalies: Array<Record<string, unknown>>;
    recommendations: CopilotRecommendation[];
  };
  data_sources: string[];
  limitations: string;
}

export const aiService = {
  chat: (question: string, conversationId?: string, datasetId?: string | null) =>
    api.post<CopilotResponse>('/ai/chat', { question, conversation_id: conversationId, dataset_id: datasetId || undefined, stream: false }),

  async streamChat(
    question: string,
    conversationId: string | undefined,
    onStep: (step: string) => void,
    onResult: (payload: CopilotResponse) => void,
    datasetId?: string | null
  ): Promise<void> {
    let gotResult = false;
    try {
      const resp = await fetch('/api/v1/ai/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, conversation_id: conversationId, dataset_id: datasetId || undefined, stream: true }),
      });

      if (!resp.ok || !resp.body) {
        throw new Error(`HTTP ${resp.status}`);
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      const processLine = (rawEvt: string) => {
        for (const subline of rawEvt.split('\n')) {
          const line = subline.trim();
          if (!line.startsWith('data:')) continue;
          const jsonStr = line.slice(5).trim();
          if (!jsonStr) continue;
          const parsed = JSON.parse(jsonStr);
          if (parsed.type === 'step') onStep(parsed.content);
          if (parsed.type === 'error') throw new Error(parsed.detail || 'Copilot streaming error');
          if (parsed.type === 'result' && parsed.payload) {
            gotResult = true;
            onResult(parsed.payload);
          }
        }
      };

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split(/\r?\n\r?\n/);
        buffer = events.pop() || '';
        for (const evt of events) {
          processLine(evt);
        }
      }

      if (buffer.trim()) {
        processLine(buffer);
      }
    } catch (streamErr) {
      if (gotResult) return;
      // Fallback seamlessly to non-streaming JSON endpoint if SSE proxy disconnects
      const fallback = await api.post<CopilotResponse>('/ai/chat', {
        question,
        conversation_id: conversationId,
        dataset_id: datasetId || undefined,
        stream: false,
      });
      if (fallback.success && fallback.data) {
        gotResult = true;
        onResult(fallback.data);
        return;
      }
      throw new Error(fallback.message || (streamErr instanceof Error ? streamErr.message : 'Copilot API error'));
    }

    if (!gotResult) {
      const fallback = await api.post<CopilotResponse>('/ai/chat', {
        question,
        conversation_id: conversationId,
        dataset_id: datasetId || undefined,
        stream: false,
      });
      if (fallback.success && fallback.data) {
        onResult(fallback.data);
        return;
      }
      throw new Error(fallback.message || 'Copilot API returned empty response.');
    }
  },

  investigate: (question: string, anomalyId?: string) =>
    api.post<CopilotResponse>('/ai/investigate', { question, anomaly_id: anomalyId }),

  listConversations: () => api.get<ConversationSummary[]>('/ai/conversations'),

  getConversation: (id: string) =>
    api.get<{
      conversation_id: string;
      title: string;
      messages: Array<{
        message_id: string;
        role: 'user' | 'assistant';
        content: string;
        structured_response?: CopilotResponse;
        execution_steps?: string[];
      }>;
    }>(`/ai/conversations/${id}`),

  deleteConversation: (id: string) => api.delete<{ deleted: boolean }>(`/ai/conversations/${id}`),

  listInsights: (refresh = false) =>
    api.get<GeneratedInsight[]>(`/ai/insights${refresh ? '?refresh=true' : ''}`),

  updateInsightStatus: (id: string, reviewStatus: 'new' | 'reviewed' | 'dismissed') =>
    fetch(`/api/v1/ai/insights/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ review_status: reviewStatus }),
    }).then((r) => r.json()),

  listRecommendations: () => api.get<CopilotRecommendation[]>('/ai/recommendations'),

  generateReport: (reportType: string, cadence: string) =>
    api.post<GeneratedAIReport>('/ai/reports/generate', { report_type: reportType, cadence }),

  listReports: () => api.get<GeneratedAIReport[]>('/ai/reports'),

  submitFeedback: (payload: { conversation_id?: string; message_id?: string; rating: number; is_helpful: boolean }) =>
    api.post('/ai/feedback', payload),

  getStatus: () =>
    api.get<{
      status: string;
      llm_provider: string;
      llm_model: string;
      llm_key_configured: boolean;
      rag_chunks_indexed: number;
    }>('/ai/status'),
};
