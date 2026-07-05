'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function MemoryObservatory() {
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const [health, obs] = await Promise.all([
        api.getMemoryHealth(),
        api.getMemoryObservatory('?limit=20&sort_by=influence_score'),
      ]);
      setReport({ health, memories: obs.memories || [] });
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading memory observatory...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Memory Observatory</h2>
      <div className="grid grid-cols-4 gap-5 mb-6">
        {[
          { label: 'Total Memories', value: report?.health?.total_memories || 0, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Stale', value: report?.health?.stale_memories || 0, gradient: 'linear-gradient(135deg, #f59e0b, #fbbf24)' },
          { label: 'High Risk', value: report?.health?.high_risk_memories || 0, gradient: 'linear-gradient(135deg, #ef4444, #f87171)' },
          { label: 'Avg Influence', value: (report?.health?.avg_influence_score || 0).toFixed(2), gradient: 'linear-gradient(135deg, #10b981, #34d399)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      <div className="glass rounded-xl p-5">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
          Top Influential Memories
        </h3>
        {(!report?.health?.top_most_influential || report.health.top_most_influential.length === 0) ? (
          <p className="text-sm text-[var(--text-muted)]">No memories tracked yet.</p>
        ) : (
          <div className="space-y-2">
            {report.health.top_most_influential.slice(0, 5).map((m: any, i: number) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <div className="flex items-center gap-3">
                  <span className="text-xs font-mono text-[var(--text-muted)] w-8 text-right">#{i + 1}</span>
                  <span className="font-mono text-xs truncate w-32">{m.memory_id?.substring(0, 16)}...</span>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-xs" style={{ color: 'var(--accent)' }}>influence: {m.influence_score?.toFixed(2)}</span>
                  <span className={`text-xs px-2 py-0.5 rounded ${m.risk_score > 0.5 ? 'badge-critical' : 'badge-success'}`}>
                    risk: {m.risk_score?.toFixed(2)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
