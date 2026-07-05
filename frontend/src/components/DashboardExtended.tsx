'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function DashboardExtended({ onAgentSelect }: { onAgentSelect: (id: string) => void }) {
  const [dashboard, setDashboard] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const d = await api.getDashboard();
      setDashboard(d);
    } catch (e) {
      try { const stats = await api.getDashboardStats(); setDashboard({ stats, system_health: 'degraded' }); } catch { }
    }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading dashboard...</p>;
  const s = dashboard?.stats || {};
  const h = dashboard?.system_health || 'unknown';

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold glow-text">CognitionOS</h2>
        <div className="flex items-center gap-2 glass rounded-lg px-3 py-1.5">
          <span className="w-2 h-2 rounded-full" style={{ background: h === 'healthy' ? 'var(--success)' : h === 'degraded' ? 'var(--warning)' : 'var(--error)', boxShadow: `0 0 8px ${h === 'healthy' ? 'var(--success)' : h === 'degraded' ? 'var(--warning)' : 'var(--error)'}` }} />
          <span className="text-xs text-[var(--text-muted)]">System: {h}</span>
        </div>
      </div>

      <div className="grid grid-cols-4 gap-5 mb-6">
        {[
          { label: 'Active Agents', value: s.total_agents, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)', subtitle: `${s.agents_active_last_hour || 0} active now` },
          { label: 'Total Events', value: s.total_events, gradient: 'linear-gradient(135deg, #10b981, #34d399)', subtitle: `${s.events_last_24h || 0} in 24h` },
          { label: 'Active Alerts', value: s.active_alerts || 0, gradient: s.active_alerts > 0 ? 'linear-gradient(135deg, #ef4444, #f87171)' : 'linear-gradient(135deg, #64748b, #94a3b8)', subtitle: `${s.critical_alerts || 0} critical` },
          { label: 'Memories Tracked', value: s.total_memories || 0, gradient: 'linear-gradient(135deg, #f59e0b, #fbbf24)', subtitle: 'knowledge graph' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
            {c.subtitle && <p className="text-xs text-[var(--text-muted)] mt-1 relative">{c.subtitle}</p>}
          </div>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-5 mb-6">
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
            Infrastructure
          </h3>
          <div className="grid grid-cols-2 gap-2">
            {[
              ['MCP Servers', s.total_mcp_servers || 0],
              ['MCP Tools', s.total_mcp_tools || 0],
              ['Deployments', s.total_deployments || 0],
              ['Incidents', s.total_incidents || 0],
            ].map(([label, val]) => (
              <div key={label as string} className="flex justify-between p-2.5 rounded-lg" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <span className="text-xs text-[var(--text-muted)]">{label as string}</span>
                <span className="text-xs font-medium">{val as number}</span>
              </div>
            ))}
          </div>
        </div>
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--success)] shadow-[0_0_6px_var(--success)]" />
            Business
          </h3>
          <div className="grid grid-cols-2 gap-2">
            {[
              ['Revenue Tracked', `$${(dashboard?.business_metrics?.total_revenue_tracked || 0).toLocaleString()}`],
              ['Customers', dashboard?.business_metrics?.customers_tracked || 0],
              ['Insights', dashboard?.business_metrics?.insights_generated || 0],
              ['Alert Types', Object.keys(dashboard?.alert_metrics?.by_type || {}).length],
            ].map(([label, val]) => (
              <div key={label as string} className="flex justify-between p-2.5 rounded-lg" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <span className="text-xs text-[var(--text-muted)]">{label as string}</span>
                <span className="text-xs font-medium">{val}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {dashboard?.recent_alerts?.length > 0 && (
        <div className="glass rounded-xl p-5 mb-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--error)] shadow-[0_0_6px_var(--error)]" />
            Recent Security Alerts
          </h3>
          <div className="space-y-2">
            {dashboard.recent_alerts.slice(0, 5).map((a: any, i: number) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <div className="flex items-center gap-3">
                  <span className="w-2 h-2 rounded-full" style={{ background: a.severity === 'critical' ? 'var(--error)' : a.severity === 'high' ? 'var(--warning)' : 'var(--text-muted)', boxShadow: a.severity === 'critical' ? '0 0 8px var(--error)' : 'none' }} />
                  <span className="text-sm">{a.alert_type}</span>
                </div>
                <span className={`text-xs px-2 py-0.5 rounded-full ${a.severity === 'critical' ? 'badge-critical' : a.severity === 'high' ? 'badge-high' : 'badge-medium'}`}>{a.severity}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {dashboard?.predictions?.length > 0 && (
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
            Predictions
          </h3>
          <div className="flex gap-3 overflow-x-auto pb-2">
            {dashboard.predictions.slice(0, 6).map((p: any, i: number) => (
              <div key={i} className="flex-shrink-0 w-56 p-4 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <p className="text-xs font-medium truncate">{p.title}</p>
                <p className="text-xs text-[var(--text-muted)] mt-2">{(p.probability * 100).toFixed(0)}% probability</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
