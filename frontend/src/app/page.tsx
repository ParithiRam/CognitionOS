'use client';

import { useState, useEffect } from 'react';
import Dashboard from '@/components/Dashboard';
import GraphExplorer from '@/components/GraphExplorer';
import AgentList from '@/components/AgentList';
import QueryBar from '@/components/QueryBar';
import MemoryObservatory from '@/components/MemoryObservatory';
import MCPIntelligence from '@/components/MCPIntelligence';
import SoftwareIntelligence from '@/components/SoftwareIntelligence';
import CompanyIntelligence from '@/components/CompanyIntelligence';
import SecurityView from '@/components/SecurityView';
import PredictiveIntelligence from '@/components/PredictiveIntelligence';
import CoordinationView from '@/components/CoordinationView';
import DashboardExtended from '@/components/DashboardExtended';
import { api } from '@/lib/api';

type View =
  | 'dashboard'
  | 'graph'
  | 'agents'
  | 'query'
  | 'memory'
  | 'mcp'
  | 'software'
  | 'company'
  | 'security'
  | 'predictions'
  | 'coordination'
  | 'extended';

const NAV_ITEMS: { id: View; label: string; icon: string }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: '◈' },
  { id: 'extended', label: 'Enterprise', icon: '◆' },
  { id: 'graph', label: 'Graph Explorer', icon: '◉' },
  { id: 'agents', label: 'Agents', icon: '●' },
  { id: 'query', label: 'Query', icon: '◇' },
  { id: 'memory', label: 'Memory Observatory', icon: '◎' },
  { id: 'mcp', label: 'MCP Intelligence', icon: '○' },
  { id: 'software', label: 'Software Intelligence', icon: '◈' },
  { id: 'company', label: 'Company Intelligence', icon: '□' },
  { id: 'security', label: 'Security', icon: '▲' },
  { id: 'predictions', label: 'Predictions', icon: '◆' },
  { id: 'coordination', label: 'Coordination', icon: '◐' },
];

export default function Home() {
  const [currentView, setCurrentView] = useState<View>('dashboard');
  const [activeAgentId, setActiveAgentId] = useState<string | null>(null);
  const [health, setHealth] = useState<{ status: string; version: string } | null>(null);

  useEffect(() => {
    api.health().then(setHealth).catch(() => setHealth(null));
  }, []);

  return (
    <div className="flex h-screen">
      <nav className="w-64 glass flex flex-col" style={{ borderRight: '1px solid rgba(51, 65, 85, 0.4)' }}>
        <div className="p-5" style={{ borderBottom: '1px solid rgba(51, 65, 85, 0.3)' }}>
          <h1 className="text-lg font-bold" style={{ background: 'linear-gradient(135deg, #60a5fa, #a78bfa)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>CognitionOS</h1>
          <p className="text-xs text-[var(--text-muted)] mt-1">
            {health ? `v${health.version}` : 'Agent Intelligence'}
          </p>
        </div>
        <div className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map((item) => (
            <button
              key={item.id}
              onClick={() => setCurrentView(item.id)}
              className={`w-full text-left px-3 py-2.5 rounded-lg text-sm font-medium sidebar-item ${
                currentView === item.id ? 'active' : 'text-[var(--text-secondary)]'
              }`}
            >
              <span className="mr-2 opacity-60">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </div>
        <div className="p-4 text-xs text-[var(--text-muted)]" style={{ borderTop: '1px solid rgba(51, 65, 85, 0.3)' }}>
          <div className="flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-[var(--success)] shadow-[0_0_6px_var(--success)]" />
            CognitionOS v0.1.0
          </div>
        </div>
      </nav>

      <main className="flex-1 flex flex-col overflow-hidden">
        <div className="flex-1 overflow-auto p-6">
          {currentView === 'dashboard' && (
            <Dashboard onAgentSelect={(id) => { setActiveAgentId(id); setCurrentView('agents'); }} />
          )}
          {currentView === 'graph' && <GraphExplorer />}
          {currentView === 'agents' && (
            <AgentList
              activeAgentId={activeAgentId}
              onAgentSelect={setActiveAgentId}
            />
          )}
          {currentView === 'query' && <QueryBar />}
          {currentView === 'memory' && <MemoryObservatory />}
          {currentView === 'mcp' && <MCPIntelligence />}
          {currentView === 'software' && <SoftwareIntelligence />}
          {currentView === 'company' && <CompanyIntelligence />}
          {currentView === 'security' && <SecurityView />}
          {currentView === 'predictions' && <PredictiveIntelligence />}
          {currentView === 'coordination' && <CoordinationView />}
          {currentView === 'extended' && <DashboardExtended onAgentSelect={(id) => { setActiveAgentId(id); setCurrentView('agents'); }} />}
        </div>
      </main>
    </div>
  );
}
