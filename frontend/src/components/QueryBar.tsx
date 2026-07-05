'use client';

import { useState } from 'react';
import { api } from '@/lib/api';

const EXAMPLE_QUERIES = [
  'Why did the agent fail?',
  'Show me the most recent agent decisions',
  'What tools are being called most frequently?',
  'Which memories influenced the last output?',
  'Show error events in the last hour',
];

export default function QueryBar() {
  const [query, setQuery] = useState('');
  const [agentId, setAgentId] = useState('');
  const [response, setResponse] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    setResponse(null);
    try {
      const result = await api.query(query, agentId || undefined);
      setResponse(result);
    } catch (e: any) {
      setError(e.message || 'Query failed');
    }
    setLoading(false);
  }

  function applyExample(q: string) { setQuery(q); }

  return (
    <div className="flex flex-col h-full">
      <h2 className="text-2xl font-bold mb-4 glow-text">Query Engine</h2>
      <p className="text-sm text-[var(--text-muted)] mb-4">
        Ask natural language questions about your agents behavior, decisions, and performance.
      </p>

      <form onSubmit={handleSubmit} className="mb-6">
        <div className="flex gap-2 mb-3">
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Why did the agent fail?"
            className="flex-1 px-4 py-3 rounded-lg text-sm focus:outline-none transition-all"
            style={{ background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(51, 65, 85, 0.4)', color: 'var(--text-primary)' }}
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-6 py-3 rounded-lg text-sm font-medium text-white transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed glow"
            style={{ background: 'var(--accent-gradient)' }}
          >
            {loading ? 'Analyzing...' : 'Ask'}
          </button>
        </div>
        <div className="flex items-center gap-2">
          <input
            type="text"
            value={agentId}
            onChange={(e) => setAgentId(e.target.value)}
            placeholder="Agent ID (optional)"
            className="px-3 py-2 rounded-lg text-xs focus:outline-none transition-all"
            style={{ background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(51, 65, 85, 0.4)', color: 'var(--text-primary)', width: '180px' }}
          />
          <span className="text-xs text-[var(--text-muted)]">Leave empty to search across all agents</span>
        </div>
      </form>

      <div className="flex flex-wrap gap-2 mb-6">
        {EXAMPLE_QUERIES.map((q) => (
          <button
            key={q}
            onClick={() => applyExample(q)}
            className="px-3 py-1.5 text-xs rounded-full transition-colors text-[var(--text-secondary)]"
            style={{ background: 'rgba(15, 23, 42, 0.6)', border: '1px solid rgba(51, 65, 85, 0.3)' }}
          >
            {q}
          </button>
        ))}
      </div>

      {error && (
        <div className="p-4 rounded-lg mb-4" style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
          <p className="text-sm" style={{ color: 'var(--error)' }}>{error}</p>
        </div>
      )}

      {loading && (
        <div className="text-center py-12">
          <p className="text-[var(--text-muted)]">Querying the knowledge graph...</p>
        </div>
      )}

      {response && (
        <div className="flex-1 overflow-auto space-y-4">
          <div className="glass rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-semibold">Answer</h3>
              <div className="flex items-center gap-3 text-xs text-[var(--text-muted)]">
                <span>Confidence: {(response.confidence * 100).toFixed(0)}%</span>
                <span>{response.query_time_ms.toFixed(0)}ms</span>
              </div>
            </div>
            <p className="text-sm leading-relaxed whitespace-pre-wrap">{response.answer}</p>
          </div>

          {response.trace_path && response.trace_path.length > 0 && (
            <div className="glass rounded-xl p-5">
              <h3 className="font-semibold mb-3">Trace Path</h3>
              <div className="space-y-2">
                {response.trace_path.map((entry: any, idx: number) => (
                  <div key={idx} className="flex items-start gap-3 p-2.5 rounded-lg transition-colors" style={{ background: 'rgba(30, 41, 59, 0.5)' }}>
                    <span className="text-xs font-mono whitespace-nowrap px-2 py-0.5 rounded" style={{ background: 'rgba(59, 130, 246, 0.1)', color: 'var(--accent)' }}>
                      {entry.event_type}
                    </span>
                    <p className="text-xs text-[var(--text-secondary)] truncate flex-1">
                      {typeof entry.data === 'string' ? entry.data.substring(0, 200) : JSON.stringify(entry.data).substring(0, 200)}
                    </p>
                    <span className="text-xs text-[var(--text-muted)] whitespace-nowrap">
                      {entry.timestamp ? new Date(entry.timestamp).toLocaleTimeString() : ''}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {response.graph_nodes && response.graph_nodes.length > 0 && (
            <div className="glass rounded-xl p-5">
              <h3 className="font-semibold mb-3">
                Graph Context ({response.graph_nodes.length} nodes, {response.graph_edges.length} edges)
              </h3>
              <div className="flex flex-wrap gap-2">
                {response.graph_nodes.slice(0, 20).map((node: any, idx: number) => (
                  <span key={idx} className="px-2.5 py-1 text-xs rounded-full" style={{ background: 'rgba(59, 130, 246, 0.1)', color: 'var(--accent)' }}>
                    {node.type || node.labels?.[0] || 'Node'}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
