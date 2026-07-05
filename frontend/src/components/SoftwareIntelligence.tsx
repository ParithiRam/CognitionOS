'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function SoftwareIntelligence() {
  const [graph, setGraph] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const data = await api.getSoftwareGraph(168);
      setGraph(data);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Software Intelligence</h2>
      <div className="grid grid-cols-4 gap-5 mb-6">
        {[
          { label: 'Repositories', value: graph?.repositories?.length || 0, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Deployments', value: graph?.deployments?.length || 0, gradient: 'linear-gradient(135deg, #10b981, #34d399)' },
          { label: 'Incidents', value: graph?.incidents?.length || 0, gradient: graph?.incidents?.length > 0 ? 'linear-gradient(135deg, #ef4444, #f87171)' : 'linear-gradient(135deg, #64748b, #94a3b8)' },
          { label: 'Causality Chains', value: graph?.causality_chains?.length || 0, gradient: 'linear-gradient(135deg, #f59e0b, #fbbf24)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      {(graph?.causality_chains?.length > 0) && (
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--warning)] shadow-[0_0_6px_var(--warning)]" />
            Deployment → Incident Causality
          </h3>
          <div className="space-y-2">
            {graph.causality_chains.map((c: any, i: number) => (
              <div key={i} className="p-4 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <div className="flex items-center justify-between">
                  <p className="text-sm font-medium">{c.incident}</p>
                  <span className={`text-xs px-2.5 py-1 rounded-full ${c.severity === 'critical' ? 'badge-critical' : c.severity === 'high' ? 'badge-high' : 'badge-medium'}`}>{c.severity}</span>
                </div>
                <p className="text-xs text-[var(--text-muted)] mt-2">
                  Service: <span className="text-[var(--text-secondary)]">{c.service}</span> &middot; Deploy: <span className="text-[var(--text-secondary)]">{c.deployment}</span> &middot; Env: <span className="text-[var(--text-secondary)]">{c.environment}</span>
                </p>
                {c.root_cause && <p className="text-xs mt-1.5 text-[var(--accent)]">Root cause: {c.root_cause}</p>}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
