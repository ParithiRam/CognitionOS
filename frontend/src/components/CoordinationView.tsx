'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function CoordinationView() {
  const [graph, setGraph] = useState<any>(null);
  const [bottlenecks, setBottlenecks] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const [g, b] = await Promise.all([api.getCoordinationGraph(), api.getBottlenecks()]);
      setGraph(g);
      setBottlenecks(b || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading coordination data...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Multi-Agent Coordination</h2>
      <div className="grid grid-cols-3 gap-5 mb-6">
        {[
          { label: 'Total Agents', value: graph?.total_agents || 0, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Dependencies', value: graph?.dependencies?.length || 0, gradient: 'linear-gradient(135deg, #10b981, #34d399)' },
          { label: 'Bottlenecks', value: bottlenecks.length, gradient: bottlenecks.length > 0 ? 'linear-gradient(135deg, #ef4444, #f87171)' : 'linear-gradient(135deg, #64748b, #94a3b8)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-5">
        {bottlenecks.length > 0 && (
          <div className="glass rounded-xl p-5">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--error)] shadow-[0_0_6px_var(--error)]" />
              Detected Bottlenecks
            </h3>
            <div className="space-y-2">
              {bottlenecks.map((b: any, i: number) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                  <div>
                    <p className="text-sm font-medium">{b.agent_id}</p>
                    <p className="text-xs text-[var(--text-muted)] mt-0.5">{b.bottleneck_type} &middot; error rate: {(b.error_rate * 100).toFixed(0)}%</p>
                  </div>
                  <span className={`text-xs px-2.5 py-1 rounded-full ${b.error_rate > 0.3 ? 'badge-critical' : 'badge-high'}`}>{b.event_count} events</span>
                </div>
              ))}
            </div>
          </div>
        )}
        {graph?.agents?.length > 0 && (
          <div className="glass rounded-xl p-5">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
              Agent Network
            </h3>
            <div className="grid grid-cols-2 gap-2">
              {graph.agents.map((a: any, i: number) => (
                <div key={i} className="p-2.5 rounded-lg transition-colors flex justify-between items-center" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                  <span className="text-sm truncate">{a.agent_id?.substring(0, 20)}</span>
                  <span className="text-xs text-[var(--text-muted)] ml-2">{a.event_count} events</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
