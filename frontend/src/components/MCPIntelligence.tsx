'use client';
import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function MCPIntelligence() {
  const [servers, setServers] = useState<any[]>([]);
  const [tools, setTools] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, []);

  async function load() {
    try {
      const data = await api.discoverMCP(50);
      setServers(data.servers || []);
      setTools(data.tools || []);
    } catch (e) { console.error(e); }
    setLoading(false);
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-6 glow-text">MCP Intelligence</h2>
      <div className="grid grid-cols-2 gap-5 mb-6">
        <div className="glass rounded-xl p-5 relative overflow-hidden">
          <div className="absolute inset-0 opacity-[0.03]" style={{ background: 'linear-gradient(135deg, #3b82f6, #60a5fa)' }} />
          <p className="text-xs text-[var(--text-muted)] relative">MCP Servers</p>
          <p className="text-2xl font-bold mt-2 relative" style={{ background: 'linear-gradient(135deg, #3b82f6, #60a5fa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{servers.length}</p>
        </div>
        <div className="glass rounded-xl p-5 relative overflow-hidden">
          <div className="absolute inset-0 opacity-[0.03]" style={{ background: 'linear-gradient(135deg, #10b981, #34d399)' }} />
          <p className="text-xs text-[var(--text-muted)] relative">Discovered Tools</p>
          <p className="text-2xl font-bold mt-2 relative" style={{ background: 'linear-gradient(135deg, #10b981, #34d399)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>{tools.length}</p>
        </div>
      </div>
      <div className="glass rounded-xl p-5">
        <h3 className="font-semibold mb-4 flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
          Registered MCP Servers
        </h3>
        {loading ? <p className="text-sm text-[var(--text-muted)]">Loading...</p> : servers.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-sm text-[var(--text-muted)]">No MCP servers registered.</p>
            <p className="text-xs text-[var(--text-muted)] mt-1">Register via POST /api/v1/mcp/servers/register</p>
          </div>
        ) : (
          <div className="space-y-2">
            {servers.map((s: any) => (
              <div key={s.server_id} className="flex items-center justify-between p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                <div>
                  <p className="text-sm font-medium">{s.name}</p>
                  <p className="text-xs text-[var(--text-muted)]">{s.provider} &middot; {s.endpoint}</p>
                </div>
                <div className="flex gap-2 text-xs">
                  <span className="px-2.5 py-1 rounded-full text-white" style={{ background: s.status === 'active' ? 'linear-gradient(135deg, #10b981, #059669)' : 'linear-gradient(135deg, #64748b, #475569)' }}>{s.status}</span>
                  <span className="px-2.5 py-1 rounded-full" style={{ background: 'rgba(59, 130, 246, 0.1)', color: 'var(--accent)' }}>{(s.tools || []).length} tools</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
