'use client';

import { useState, useEffect, useRef } from 'react';
import { api } from '@/lib/api';

declare global {
  interface Window {
    ForceGraph2D?: any;
  }
}

const NODE_COLORS: Record<string, string> = {
  Agent: '#3b82f6',
  Prompt: '#10b981',
  Memory: '#f59e0b',
  ToolCall: '#8b5cf6',
  Output: '#ec4899',
  Decision: '#06b6d4',
  Event: '#64748b',
  Error: '#ef4444',
  Task: '#f97316',
  Knowledge: '#14b8a6',
};

const LINK_COLORS: Record<string, string> = {
  RECEIVED: '#3b82f6',
  USED_MEMORY: '#f59e0b',
  CALLED_TOOL: '#8b5cf6',
  GENERATED: '#ec4899',
  MADE_DECISION: '#06b6d4',
  FAILED_DURING: '#ef4444',
  CREATED: '#10b981',
  REFERENCED: '#14b8a6',
};

export default function GraphExplorer() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [nodes, setNodes] = useState<any[]>([]);
  const [edges, setEdges] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [graphLoaded, setGraphLoaded] = useState(false);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const graphInstance = useRef<any>(null);

  useEffect(() => { loadGraph(); }, []);
  useEffect(() => {
    if (!graphLoaded || !containerRef.current || nodes.length === 0) return;
    renderGraph();
  }, [graphLoaded, nodes, edges]);

  async function loadGraph() {
    try {
      const data = await api.exploreGraph({ limit: 100 });
      setNodes(data.nodes.map((n: any) => ({
        id: n.id, name: n.type || n.labels?.[0] || 'Node',
        type: n.type || n.labels?.[0] || 'unknown', val: 1,
      })));
      setEdges(data.edges.map((e: any) => ({ source: e.source, target: e.target, type: e.type })));
    } catch (e) { console.error('Failed to load graph', e); }
    setLoading(false);
    setGraphLoaded(true);
  }

  async function renderGraph() {
    const container = containerRef.current;
    if (!container) return;
    try {
      const mod = await import('react-force-graph-2d');
      const ForceGraph2D: any = mod.default;
      if (graphInstance.current) graphInstance.current.destroy();

      const graphData = {
        nodes: nodes.map((n) => ({ ...n, color: NODE_COLORS[n.type] || '#475569', nodeType: n.type })),
        links: edges.map((e) => ({ source: e.source, target: e.target, color: LINK_COLORS[e.type] || '#334155', linkType: e.type })),
      };

      graphInstance.current = ForceGraph2D()(container)
        .graphData(graphData)
        .nodeColor((n: any) => n.color)
        .nodeLabel((n: any) => `${n.name}\nID: ${n.id}`)
        .linkColor((l: any) => l.color)
        .linkLabel((l: any) => l.linkType)
        .linkDirectionalParticles(2)
        .linkDirectionalParticleWidth(2)
        .nodeRelSize(6)
        .width(container.clientWidth)
        .height(container.clientHeight)
        .onNodeClick((node: any) => setSelectedNode(node))
        .d3VelocityDecay(0.3)
        .d3AlphaDecay(0.02)
        .backgroundColor('#0b0f1a');
    } catch (e) { console.error('Failed to render force graph', e); }
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-2xl font-bold glow-text">Graph Explorer</h2>
        <button onClick={loadGraph} className="px-5 py-2 rounded-lg text-sm font-medium text-white transition-all duration-200 glow"
          style={{ background: 'var(--accent-gradient)' }}>
          ⟳ Refresh
        </button>
      </div>

      {loading && <div className="flex items-center justify-center py-20"><p className="text-[var(--text-muted)]">Loading graph data...</p></div>}
      {!loading && nodes.length === 0 && (
        <div className="text-center py-20">
          <p className="text-[var(--text-muted)] mb-2">No graph data available</p>
          <p className="text-sm text-[var(--text-muted)]">Ingest agent events to build the knowledge graph.</p>
        </div>
      )}

      <div className="flex gap-4 flex-1 min-h-0">
        <div ref={containerRef} className="flex-1 rounded-xl min-h-[500px]" style={{ background: '#0b0f1a', border: '1px solid rgba(51, 65, 85, 0.4)' }} />
        {selectedNode && (
          <div className="w-72 glass rounded-xl p-5">
            <h3 className="font-semibold mb-3 flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full" style={{ background: NODE_COLORS[selectedNode.nodeType || selectedNode.type] || '#475569' }} />
              Node Details
            </h3>
            <div className="space-y-3 text-sm">
              <div>
                <span className="text-xs text-[var(--text-muted)]">ID</span>
                <p className="font-mono text-xs break-all text-[var(--text-secondary)] mt-0.5">{selectedNode.id}</p>
              </div>
              <div>
                <span className="text-xs text-[var(--text-muted)]">Type</span>
                <p className="mt-0.5">
                  <span className="px-2 py-0.5 rounded text-xs font-medium" style={{ background: `${NODE_COLORS[selectedNode.nodeType || selectedNode.type]}20`, color: NODE_COLORS[selectedNode.nodeType || selectedNode.type] }}>
                    {selectedNode.nodeType || selectedNode.type}
                  </span>
                </p>
              </div>
              <div>
                <span className="text-xs text-[var(--text-muted)]">Label</span>
                <p className="mt-0.5">{selectedNode.name}</p>
              </div>
            </div>
            <button onClick={() => setSelectedNode(null)} className="mt-4 text-xs text-[var(--accent)] hover:text-[var(--accent-hover)] transition-colors">Close</button>
          </div>
        )}
      </div>

      <div className="flex flex-wrap gap-3 mt-4 text-xs text-[var(--text-muted)]">
        {Object.entries(NODE_COLORS).map(([type, color]) => (
          <span key={type} className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full" style={{ background: color, boxShadow: `0 0 6px ${color}` }} />
            {type}
          </span>
        ))}
      </div>
    </div>
  );
}
