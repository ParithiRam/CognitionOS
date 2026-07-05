export interface AgentSummary {
  agent_id: string;
  name: string;
  type: string;
  framework: string;
  total_events: number;
  error_count: number;
  tool_call_count: number;
  last_event: string;
  created_at: string;
  last_seen: string;
}

export interface AgentEvent {
  event_id: string;
  event_type: string;
  event_data: string;
  timestamp: string;
  trace_id: string;
  relationship?: string;
}

export interface GraphNode {
  id: string;
  labels?: string[];
  type?: string;
  data?: string;
  timestamp?: string;
}

export interface GraphEdge {
  source: string;
  target: string;
  type: string;
  timestamp?: string;
}

export interface QueryResponse {
  answer: string;
  trace_path: TraceEntry[];
  confidence: number;
  query_time_ms: number;
  graph_nodes: GraphNode[];
  graph_edges: GraphEdge[];
}

export interface TraceEntry {
  event_type: string;
  data: string;
  timestamp: string;
}

export interface SecurityAlert {
  alert_id: string;
  severity: string;
  alert_type: string;
  description: string;
  source_agent_id?: string;
  affected_agent_ids: string[];
  timestamp: string;
}

export interface DashboardStats {
  total_agents: number;
  total_events: number;
  total_memories: number;
  active_alerts: number;
  critical_alerts: number;
  total_deployments: number;
  total_incidents: number;
  total_mcp_servers: number;
  total_mcp_tools: number;
  events_last_hour: number;
  events_last_24h: number;
  agents_active_last_hour: number;
}

export interface FullDashboard {
  stats: DashboardStats;
  event_metrics: { event_type_distribution: Record<string, number>; error_rate: number };
  alert_metrics: { total: number; by_severity: Record<string, number>; by_type: Record<string, number> };
  memory_metrics: { total_memories: number; avg_influence: number; stale_memories: number; high_risk_memories: number };
  business_metrics: { total_revenue_tracked: number; customers_tracked: number; insights_generated: number };
  top_agents: any[];
  recent_alerts: any[];
  predictions: any[];
  system_health: string;
}

export interface MemoryHealth {
  total_memories: number;
  active_memories: number;
  stale_memories: number;
  high_risk_memories: number;
  avg_influence_score: number;
  avg_trust_score: number;
  avg_freshness_score: number;
  top_most_influential: any[];
}

export interface MCPServer {
  server_id: string;
  name: string;
  endpoint: string;
  provider: string;
  status: string;
  tools: string[];
}

export interface SoftwareGraph {
  repositories: any[];
  deployments: any[];
  incidents: any[];
  services: any[];
  causality_chains: any[];
}

export interface SecurityDashboardData {
  total_alerts: number;
  critical_alerts: number;
  active_attacks: number;
  top_attack_types: Record<string, number>;
  agents_at_risk: string[];
  recent_events: any[];
}

export interface AlertSummary {
  total: number;
  by_type: Record<string, number>;
  by_severity: Record<string, number>;
}

export interface PredictionsResponse {
  predictions: any[];
  agent_risks: any[];
  memory_decays: any[];
  top_risk: any;
}

export interface CoordinationGraph {
  agents: any[];
  dependencies: any[];
  bottlenecks: any[];
  total_agents: number;
}

export interface RevenueAnalysis {
  total_revenue: number;
  mrr: number;
  arr: number;
  new_customers: number;
  revenue_by_source: Record<string, number>;
  revenue_trend: { date: string; amount: number }[];
}
