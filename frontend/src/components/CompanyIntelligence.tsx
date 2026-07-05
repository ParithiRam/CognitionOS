'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function CompanyIntelligence() {
  const [revenue, setRevenue] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const data = await api.getRevenueAnalysis(30);
      setRevenue(data);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  if (loading) return <p className="text-[var(--text-muted)]">Loading...</p>;

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">Company Intelligence</h2>
      <div className="grid grid-cols-4 gap-5 mb-6">
        {[
          { label: 'Total Revenue', value: `$${(revenue?.total_revenue || 0).toLocaleString()}`, gradient: 'linear-gradient(135deg, #10b981, #34d399)' },
          { label: 'MRR', value: `$${(revenue?.mrr || 0).toLocaleString()}`, gradient: 'linear-gradient(135deg, #3b82f6, #60a5fa)' },
          { label: 'Customers', value: revenue?.new_customers || 0, gradient: 'linear-gradient(135deg, #8b5cf6, #a78bfa)' },
          { label: 'Revenue Sources', value: Object.keys(revenue?.revenue_by_source || {}).length, gradient: 'linear-gradient(135deg, #06b6d4, #22d3ee)' },
        ].map(c => (
          <div key={c.label} className="glass rounded-xl p-5 relative overflow-hidden">
            <div className="absolute inset-0 opacity-[0.03]" style={{ background: c.gradient }} />
            <p className="text-xs text-[var(--text-muted)] relative">{c.label}</p>
            <p className="text-2xl font-bold mt-2 relative" style={{ background: c.gradient, WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{c.value}</p>
          </div>
        ))}
      </div>
      {revenue?.revenue_by_source && Object.keys(revenue.revenue_by_source).length > 0 && (
        <div className="glass rounded-xl p-5">
          <h3 className="font-semibold mb-4 flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--success)] shadow-[0_0_6px_var(--success)]" />
            Revenue by Source
          </h3>
          <div className="space-y-2">
            {Object.entries(revenue.revenue_by_source).map(([source, amount]: any) => (
              <div key={source} className="flex items-center justify-between p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <span className="text-sm">{source}</span>
                <span className="text-sm font-medium" style={{ color: 'var(--success)' }}>${amount.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
