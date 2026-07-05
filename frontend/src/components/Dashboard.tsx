'use client';

import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function Dashboard({ onAgentSelect }: { onAgentSelect: (id: string) => void }) {
  const [stats, setStats] = useState({ total_agents: 0, total_events: 0, error_count: 0, recent_agents: [] as any[] });
  const [loading, setLoading] = useState(true);

  useEffect(() => { loadData(); }, []);

  async function loadData() {
    try {
      const agents = await api.listAgents(10);
      const errorCount = agents.agents.filter((a: any) => a.error_count > 0).length;
      setStats({
        total_agents: agents.total,
        total_events: agents.agents.reduce((s: number, a: any) => s + (a.total_events || 0), 0),
        error_count: errorCount,
        recent_agents: agents.agents.slice(0, 5),
      });
    } catch (e) { console.error('Failed to load dashboard', e); }
    setLoading(false);
  }

  const cards = [
    { label: 'Active Agents', value: stats.total_agents, gradient: 'linear-gradient(135deg, #3b82f6, #2563eb)' },
    { label: 'Total Events', value: stats.total_events, gradient: 'linear-gradient(135deg, #10b981, #059669)' },
    { label: 'Agents with Errors', value: stats.error_count, gradient: stats.error_count > 0 ? 'linear-gradient(135deg, #ef4444, #dc2626)' : 'linear-gradient(135deg, #64748b, #475569)' },
  ];

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Dashboard</h2>
      <div className="grid grid-cols-3 gap-5 mb-8">
        {cards.map((card) => (
          <div key={card.label} className="rounded-xl p-5 relative overflow-hidden" style={{ background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(51, 65, 85, 0.4)' }}>
            <div className="absolute inset-0 opacity-5" style={{ background: card.gradient }} />
            <p className="text-sm text-[var(--text-muted)] relative">{card.label}</p>
            <p className="text-3xl font-bold mt-2 relative" style={{ background: card.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              {loading ? '...' : card.value}
            </p>
          </div>
        ))}
      </div>

      <div className="glass rounded-xl p-5">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
          Recent Agents
        </h3>
        {loading ? (
          <p className="text-[var(--text-muted)]">Loading...</p>
        ) : stats.recent_agents.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-[var(--text-muted)] mb-2">No agents detected yet</p>
            <p className="text-sm text-[var(--text-muted)]">Install the CognitionOS SDK and instrument your agents to see them here.</p>
          </div>
        ) : (
          <table className="w-full">
            <thead>
              <tr className="text-left text-sm text-[var(--text-muted)]" style={{ borderBottom: '1px solid rgba(51, 65, 85, 0.3)' }}>
                <th className="pb-3 font-medium">Name</th>
                <th className="pb-3 font-medium">Type</th>
                <th className="pb-3 font-medium">Framework</th>
                <th className="pb-3 font-medium">Events</th>
                <th className="pb-3 font-medium">Errors</th>
                <th className="pb-3 font-medium">Last Seen</th>
              </tr>
            </thead>
            <tbody>
              {stats.recent_agents.map((agent: any) => (
                <tr key={agent.id || agent.name}
                  className="hover:bg-[var(--surface-hover)] cursor-pointer transition-colors"
                  style={{ borderBottom: '1px solid rgba(51, 65, 85, 0.2)' }}
                  onClick={() => onAgentSelect(agent.id?.replace('agent:', '') || agent.name)}>
                  <td className="py-3 text-sm font-medium">{agent.name}</td>
                  <td className="py-3 text-sm text-[var(--text-secondary)]">{agent.type}</td>
                  <td className="py-3 text-sm text-[var(--text-secondary)]">{agent.framework}</td>
                  <td className="py-3 text-sm">{agent.total_events || 0}</td>
                  <td className="py-3 text-sm">
                    <span style={{ color: (agent.error_count || 0) > 0 ? 'var(--error)' : 'var(--success)' }}>
                      {agent.error_count || 0}
                    </span>
                  </td>
                  <td className="py-3 text-sm text-[var(--text-muted)]">
                    {agent.last_seen ? new Date(agent.last_seen).toLocaleString() : '-'}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
