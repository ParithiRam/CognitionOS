'use client';

import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

export default function AgentList({
  activeAgentId,
  onAgentSelect,
}: {
  activeAgentId: string | null;
  onAgentSelect: (id: string | null) => void;
}) {
  const [agents, setAgents] = useState<any[]>([]);
  const [agentTraces, setAgentTraces] = useState<any[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<string | null>(activeAgentId);
  const [loading, setLoading] = useState(true);
  const [traceLoading, setTraceLoading] = useState(false);

  useEffect(() => { loadAgents(); }, []);
  useEffect(() => {
    if (selectedAgent) { loadTraces(selectedAgent); }
    else { setAgentTraces([]); }
  }, [selectedAgent]);

  async function loadAgents() {
    try { const data = await api.listAgents(100); setAgents(data.agents); }
    catch (e) { console.error('Failed to load agents', e); }
    setLoading(false);
  }

  async function loadTraces(agentId: string) {
    setTraceLoading(true);
    try {
      const id = agentId.startsWith('agent:') ? agentId.replace('agent:', '') : agentId;
      const data = await api.getAgentTraces(id, 50);
      setAgentTraces(data.events);
    } catch (e) { console.error('Failed to load traces', e); setAgentTraces([]); }
    setTraceLoading(false);
  }

  function handleAgentClick(agentId: string) {
    const id = agentId.replace('agent:', '');
    setSelectedAgent(id);
    onAgentSelect(id);
  }

  return (
    <div className="flex gap-4 h-full">
      <div className="w-1/3 glass rounded-xl p-4 overflow-auto">
        <h2 className="text-lg font-bold mb-4 flex items-center gap-2">
          <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
          Agents
        </h2>
        {loading ? (
          <p className="text-[var(--text-muted)] text-sm">Loading...</p>
        ) : agents.length === 0 ? (
          <div className="text-center py-8">
            <p className="text-[var(--text-muted)] text-sm">No agents found</p>
          </div>
        ) : (
          <div className="space-y-2">
            {agents.map((agent: any) => (
              <button
                key={agent.id}
                onClick={() => handleAgentClick(agent.id)}
                className={`w-full text-left p-3 rounded-lg transition-all ${
                  selectedAgent === agent.id?.replace('agent:', '')
                    ? 'sidebar-item active'
                    : 'hover:bg-[var(--surface-hover)]'
                }`}
                style={selectedAgent === agent.id?.replace('agent:', '') ? {} : { border: '1px solid transparent' }}
              >
                <p className="font-medium text-sm">{agent.name}</p>
                <div className="flex gap-3 mt-1.5 text-xs text-[var(--text-muted)]">
                  <span>{agent.type}</span>
                  <span>{agent.framework}</span>
                  <span>{agent.total_events || 0} events</span>
                </div>
                {(agent.error_count || 0) > 0 && (
                  <p className="text-xs mt-1.5 flex items-center gap-1">
                    <span className="w-1.5 h-1.5 rounded-full bg-[var(--error)] shadow-[0_0_4px_var(--error)]" />
                    <span style={{ color: 'var(--error)' }}>{agent.error_count} errors</span>
                  </p>
                )}
              </button>
            ))}
          </div>
        )}
      </div>

      <div className="flex-1 glass rounded-xl p-4 overflow-auto">
        {!selectedAgent ? (
          <div className="text-center py-16">
            <p className="text-[var(--text-muted)]">Select an agent to view traces</p>
          </div>
        ) : traceLoading ? (
          <p className="text-[var(--text-muted)]">Loading traces...</p>
        ) : agentTraces.length === 0 ? (
          <div className="text-center py-16">
            <p className="text-[var(--text-muted)] mb-2">No traces for this agent</p>
            <p className="text-sm text-[var(--text-muted)]">Events will appear here once the agent is instrumented.</p>
          </div>
        ) : (
          <div>
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-[var(--accent)] shadow-[0_0_6px_var(--accent)]" />
              Trace: {selectedAgent}
              <span className="text-sm font-normal text-[var(--text-muted)] ml-1">({agentTraces.length} events)</span>
            </h3>
            <div className="space-y-2">
              {agentTraces.map((event: any, idx: number) => (
                <div key={event.event_id || idx} className="p-3 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-xs font-mono px-2 py-0.5 rounded" style={{ background: 'rgba(59, 130, 246, 0.1)', color: 'var(--accent)' }}>
                      {event.event_type}
                    </span>
                    <span className="text-xs text-[var(--text-muted)]">
                      {event.timestamp ? new Date(event.timestamp).toLocaleString() : '-'}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--text-secondary)] truncate">
                    {event.event_data || event.data || '-'}
                  </p>
                  {event.relationship && (
                    <span className="inline-block mt-1 text-xs text-[var(--text-muted)]">
                      via {event.relationship}
                    </span>
                  )}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
