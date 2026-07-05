'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function PredictiveIntelligence() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const predictions = await api.getPredictions();
      setData(predictions);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading predictions...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Predictive Intelligence</h2>
      <div className="grid grid-cols-3 gap-5 mb-6">
        {[
          { label: 'Predictions', value: data?.predictions?.length || 0, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Agent Risk Assessments', value: data?.agent_risks?.length || 0, gradient: 'linear-gradient(135deg, #f59e0b, #fbbf24)' },
          { label: 'Memory Decay Warnings', value: data?.memory_decays?.length || 0, gradient: 'linear-gradient(135deg, #8b5cf6, #a78bfa)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      {data?.predictions?.length > 0 && (
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
            Active Predictions
          </h3>
          <div className="grid grid-cols-2 gap-3">
            {data.predictions.slice(0, 6).map((p: any, i: number) => (
              <div key={i} className="p-4 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <div className="flex items-start justify-between gap-3">
                  <p className="text-sm font-medium flex-1">{p.title}</p>
                  <span className={`text-xs px-2.5 py-1 rounded-full whitespace-nowrap ${
                    p.risk_score > 0.7 ? 'badge-critical' : p.risk_score > 0.3 ? 'badge-high' : 'badge-medium'
                  }`}>{(p.probability * 100).toFixed(0)}%</span>
                </div>
                <p className="text-xs text-[var(--text-muted)] mt-2">{p.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
