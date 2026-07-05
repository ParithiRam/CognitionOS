'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function SecurityView() {
  const [dashboard, setDashboard] = useState<any>(null);
  const [alerts, setAlerts] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const [d, a] = await Promise.all([api.getSecurityDashboard(), api.getAlertSummary()]);
      setDashboard(d);
      setAlerts(a);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading security data...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Agent Security</h2>
      <div className="grid grid-cols-4 gap-5 mb-6">
        {[
          { label: 'Total Alerts', value: dashboard?.total_alerts || 0, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Critical', value: dashboard?.critical_alerts || 0, gradient: 'linear-gradient(135deg, #ef4444, #f87171)' },
          { label: 'Active Attacks', value: dashboard?.active_attacks || 0, gradient: 'linear-gradient(135deg, #f59e0b, #fbbf24)' },
          { label: 'Agents at Risk', value: (dashboard?.agents_at_risk || []).length, gradient: 'linear-gradient(135deg, #8b5cf6, #a78bfa)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      <div className="grid grid-cols-2 gap-5">
        {alerts?.by_type && (
          <div className="glass rounded-xl p-5">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
              Alerts by Type
            </h3>
            {Object.keys(alerts.by_type).length === 0 ? (
              <p className="text-sm text-[var(--text-muted)]">No alerts</p>
            ) : (
              <div className="space-y-2">
                {Object.entries(alerts.by_type).map(([type, count]: any) => (
                  <div key={type} className="flex items-center justify-between p-2 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                    <span className="text-sm">{type}</span>
                    <span className="text-sm font-medium" style={{ color: 'var(--accent)' }}>{count as number}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
        {dashboard?.top_attack_types && (
          <div className="glass rounded-xl p-5">
            <h3 className="font-semibold mb-4 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--error)] shadow-[0_0_6px_var(--error)]" />
              Attack Type Distribution
            </h3>
            {Object.keys(dashboard.top_attack_types).length === 0 ? (
              <p className="text-sm text-[var(--text-muted)]">No attacks detected</p>
            ) : (
              <div className="space-y-2">
                {Object.entries(dashboard.top_attack_types).map(([type, count]: any) => (
                  <div key={type} className="flex items-center justify-between p-2 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                    <span className="text-sm">{type}</span>
                    <span className="text-sm font-medium" style={{ color: 'var(--error)' }}>{count as number}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
