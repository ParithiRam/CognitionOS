const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

async function fetchApi<T>(
  endpoint: string,
  options?: RequestInit
): Promise<T> {
  const url = `${API_URL}/api/v1${endpoint}`;
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API error ${res.status}: ${error}`);
  }
  return res.json();
}

export const api = {
  // ── Existing ──
  listAgents: (limit = 50) =>
    fetchApi<{ agents: any[]; total: number }>(`/agents/?limit=${limit}`),
  getAgent: (id: string) => fetchApi<any>(`/agents/${id}`),
  getAgentTraces: (id: string, limit = 100) =>
    fetchApi<{ agent_id: string; events: any[]; total: number }>(`/agents/${id}/traces?limit=${limit}`),
  query: (query: string, agentId?: string) =>
    fetchApi<any>(`/query/`, {
      method: 'POST',
      body: JSON.stringify({ query, agent_id: agentId || undefined, time_range_hours: 24 }),
    }),
  exploreGraph: (params: { node_type?: string; agent_id?: string; limit?: number }) =>
    fetchApi<any>(`/graph/explore`, { method: 'POST', body: JSON.stringify({ ...params, offset: 0 }) }),
  health: () => fetchApi<{ status: string; version: string; features?: string[] }>('/health', { cache: 'no-store' }),

  // ── Dashboard ──
  getDashboard: () => fetchApi<any>('/dashboard/'),
  getDashboardStats: () => fetchApi<any>('/dashboard/stats'),

  // ── Memory Observatory ──
  getMemoryHealth: () => fetchApi<any>('/memory/health'),
  getMemoryObservatory: (params?: string) => fetchApi<any>(`/memory/observatory${params || ''}`),
  getMemoryInfluence: (memoryId: string) => fetchApi<any>(`/memory/influence/${memoryId}`),

  // ── MCP Intelligence ──
  registerMCPServer: (server: any) =>
    fetchApi<any>('/mcp/servers/register', { method: 'POST', body: JSON.stringify(server) }),
  discoverMCP: (limit = 50) => fetchApi<any>(`/mcp/discover?limit=${limit}`),
  queryMCP: (task: string, capabilities: string[] = []) =>
    fetchApi<any>('/mcp/query', { method: 'POST', body: JSON.stringify({ task_description: task, agent_capabilities: capabilities }) }),

  // ── Software Intelligence ──
  reportIncident: (incident: any) =>
    fetchApi<any>('/software/incidents/report', { method: 'POST', body: JSON.stringify(incident) }),
  getSoftwareGraph: (hours = 168) =>
    fetchApi<any>('/software/graph', { method: 'POST', body: JSON.stringify({ time_range_hours: hours }) }),
  getServiceHealth: (service: string) => fetchApi<any>(`/software/services/${service}/health`),

  // ── Company Intelligence ──
  ingestBusinessEntity: (entity: any) =>
    fetchApi<any>('/company/ingest', { method: 'POST', body: JSON.stringify(entity) }),
  getRevenueAnalysis: (days = 30) => fetchApi<any>(`/company/revenue?days=${days}`),
  getCustomer360: (id: string) => fetchApi<any>(`/company/customers/${id}/360`),

  // ── Security ──
  getSecurityDashboard: () => fetchApi<any>('/security/dashboard'),
  getSecurityAlerts: (type = '', severity = '', limit = 50) =>
    fetchApi<any>(`/security/alerts?alert_type=${type}&severity=${severity}&limit=${limit}`),
  getAlertSummary: () => fetchApi<any>('/security/alerts/summary'),
  getAgentThreatProfile: (agentId: string) => fetchApi<any>(`/security/agents/${agentId}/threat-profile`),

  // ── Predictive Intelligence ──
  getPredictions: () => fetchApi<any>('/predict/'),
  getAgentRisk: (agentId: string) => fetchApi<any>(`/predict/agents/${agentId}/risk`),

  // ── Multi-Agent Coordination ──
  getCoordinationGraph: () => fetchApi<any>('/coordination/graph'),
  getBottlenecks: () => fetchApi<any>('/coordination/bottlenecks'),
  getWorkflowTimeline: (traceId: string) => fetchApi<any>(`/coordination/traces/${traceId}/timeline`),
};
