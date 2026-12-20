import { useCallback, useEffect, useMemo, useState } from 'react';
import {
  Background,
  ConnectionMode,
  Controls,
  MarkerType,
  MiniMap,
  Position,
  ReactFlow,
  addEdge,
  useNodesState,
  type Connection,
  type Edge,
  type Node,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { fetchCaseGraph, testTheory } from '../../api/caseApi';
import type {
  CaseData,
  CaseGraphResponse,
  HistoryResponse,
  TheoryResult,
  WhatIfResponse,
} from '../../types/case';

interface EvidenceBoardTabProps {
  caseData: CaseData;
  disabledClueIds: string[];
  whatIfResult: WhatIfResponse | null;
  history: HistoryResponse | null;
  onToggleDisableClue: (clueId: string) => void;
  onUndo: () => void;
  onRedo: () => void;
}

const storageKeyForCase = (caseId: string) => `paradox-lab:player-links:${caseId}`;

interface SavedPlayerLink {
  id: string;
  source: string;
  target: string;
}

function loadPlayerLinks(caseId: string): SavedPlayerLink[] {
  try {
    const raw = window.localStorage.getItem(storageKeyForCase(caseId));
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

const EDGE_COLORS: Record<string, string> = {
  points_to: '#e8a838',
  contradicts: '#d64c3c',
  present_at: '#6ba362',
  linked_event: '#60a5fa',
};

function layoutGraphNodes(
  graph: CaseGraphResponse,
  disabledSet: Set<string>,
  pathSet: Set<string>,
): Node[] {
  const byType: Record<string, typeof graph.nodes> = {
    suspect: [],
    clue: [],
    event: [],
    place: [],
  };
  for (const n of graph.nodes) {
    (byType[n.type] ?? (byType[n.type] = [])).push(n);
  }

  const columns: Array<{ type: string; x: number; gap: number; bg: string; border: string; text: string; width: number }> = [
    { type: 'suspect', x: 30, gap: 110, bg: '#f7eed6', border: '#7f2319', text: '#261811', width: 170 },
    { type: 'clue', x: 265, gap: 115, bg: '#fff9ea', border: '#9c681c', text: '#261811', width: 225 },
    { type: 'event', x: 560, gap: 120, bg: '#eef7ec', border: '#355730', text: '#172b15', width: 195 },
    { type: 'place', x: 810, gap: 90, bg: '#ede9fe', border: '#5b21b6', text: '#2e1065', width: 155 },
  ];

  const nodes: Node[] = [];
  for (const col of columns) {
    const items = byType[col.type] ?? [];
    items.forEach((n, idx) => {
      const isDisabled = col.type === 'clue' && disabledSet.has(n.id);
      const inPath = pathSet.has(n.id);
      const shortLabel = n.label.length > 56 ? `${n.label.slice(0, 56)}…` : n.label;
      nodes.push({
        id: n.id,
        position: { x: col.x, y: 40 + idx * col.gap },
        sourcePosition: Position.Right,
        targetPosition: Position.Left,
        data: {
          label: `${col.type.toUpperCase()} · ${n.id.replace('place:', '')}\n${shortLabel}`,
        },
        style: {
          background: isDisabled ? '#fee2e2' : col.bg,
          color: col.text,
          border: inPath
            ? '3px solid #f5cb73'
            : isDisabled
              ? '2px dashed #dc2626'
              : `2px solid ${col.border}`,
          boxShadow: inPath
            ? '0 0 0 4px rgba(245, 203, 115, 0.45), 0 6px 14px rgba(0,0,0,0.4)'
            : '0 4px 10px rgba(0,0,0,0.35)',
          opacity: isDisabled ? 0.58 : 1,
          borderRadius: 2,
          padding: '8px 10px',
          width: col.width,
          fontFamily: "'Courier Prime', monospace",
          fontSize: 11,
          fontWeight: col.type === 'suspect' ? 700 : 500,
          whiteSpace: 'pre-line',
        },
      });
    });
  }
  return nodes;
}

export function EvidenceBoardTab({
  caseData,
  disabledClueIds,
  whatIfResult,
  history,
  onToggleDisableClue,
  onUndo,
  onRedo,
}: EvidenceBoardTabProps) {
  const [graph, setGraph] = useState<CaseGraphResponse | null>(null);
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [playerLinks, setPlayerLinks] = useState<SavedPlayerLink[]>(() =>
    loadPlayerLinks(caseData.case_id),
  );
  const [theorySuspectId, setTheorySuspectId] = useState<string>(
    caseData.suspects[0]?.suspect_id ?? '',
  );
  const [theoryResult, setTheoryResult] = useState<TheoryResult | null>(null);
  const [isTesting, setIsTesting] = useState(false);

  const [pathFrom, setPathFrom] = useState<string>('');
  const [pathTo, setPathTo] = useState<string>('');
  const [shortestPath, setShortestPath] = useState<string[]>([]);

  const disabledSet = useMemo(() => new Set(disabledClueIds), [disabledClueIds]);

  const pathSet = useMemo(() => new Set(shortestPath), [shortestPath]);

  useEffect(() => {
    let active = true;
    fetchCaseGraph(caseData.case_id)
      .then((data) => {
        if (!active) return;
        setGraph(data);
        setNodes(layoutGraphNodes(data, disabledSet, pathSet));
        const suspects = data.nodes.filter((n) => n.type === 'suspect');
        const places = data.nodes.filter((n) => n.type === 'place');
        if (suspects[0] && !pathFrom) setPathFrom(suspects[0].id);
        if (places[0] && !pathTo) setPathTo(places[0].id);
      })
      .catch(() => {
        // Fallback keeps canvas usable even if offline.
      });
    return () => {
      active = false;
    };
  }, [caseData.case_id]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    setTheorySuspectId(caseData.suspects[0]?.suspect_id ?? '');
    setTheoryResult(null);
    setShortestPath([]);
    setPlayerLinks(loadPlayerLinks(caseData.case_id));
  }, [caseData.case_id, caseData.suspects]);

  useEffect(() => {
    if (!graph) return;
    setNodes(layoutGraphNodes(graph, disabledSet, pathSet));
  }, [graph, disabledSet, pathSet, setNodes]);

  useEffect(() => {
    try {
      window.localStorage.setItem(storageKeyForCase(caseData.case_id), JSON.stringify(playerLinks));
    } catch {
      // Ignore quota errors.
    }
  }, [caseData.case_id, playerLinks]);

  const factEdges: Edge[] = useMemo(() => {
    if (!graph) return [];
    const pathPairs = new Set<string>();
    for (let i = 0; i < shortestPath.length - 1; i++) {
      pathPairs.add(`${shortestPath[i]}|${shortestPath[i + 1]}`);
      pathPairs.add(`${shortestPath[i + 1]}|${shortestPath[i]}`);
    }
    return graph.edges.map((edge) => {
      const color = EDGE_COLORS[edge.type] ?? '#d99b38';
      const isHighlighted = pathPairs.has(`${edge.source}|${edge.target}`);
      const isIgnored = disabledSet.has(edge.source) || disabledSet.has(edge.target);
      return {
        id: edge.id,
        source: edge.source,
        target: edge.target,
        label: edge.type.replace('_', ' '),
        animated: isHighlighted || edge.type === 'contradicts',
        selectable: false,
        deletable: false,
        style: {
          stroke: isHighlighted ? '#f5cb73' : color,
          strokeWidth: isHighlighted ? 3.5 : 2,
          strokeDasharray: edge.type === 'contradicts' ? '6 4' : undefined,
          opacity: isIgnored ? 0.25 : 0.9,
        },
        labelStyle: { fill: '#f6e7c8', fontSize: 9, fontFamily: 'monospace' },
        labelBgStyle: { fill: '#1b120e', fillOpacity: 0.85 },
        markerEnd: { type: MarkerType.ArrowClosed, color: isHighlighted ? '#f5cb73' : color },
      };
    });
  }, [graph, disabledSet, shortestPath]);

  const playerEdges: Edge[] = useMemo(
    () =>
      playerLinks.map((link) => ({
        id: link.id,
        source: link.source,
        target: link.target,
        label: 'theory link',
        animated: true,
        style: { stroke: '#a855f7', strokeWidth: 2.5 },
        labelStyle: { fill: '#f5f3ff', fontSize: 9, fontFamily: 'monospace' },
        labelBgStyle: { fill: '#3b0764' },
        markerEnd: { type: MarkerType.ArrowClosed, color: '#a855f7' },
      })),
    [playerLinks],
  );

  const allEdges = useMemo(() => [...factEdges, ...playerEdges], [factEdges, playerEdges]);

  const handleConnect = useCallback((connection: Connection) => {
    if (!connection.source || !connection.target || connection.source === connection.target) return;
    const newLink: SavedPlayerLink = {
      id: `player:${connection.source}->${connection.target}`,
      source: connection.source,
      target: connection.target,
    };
    setPlayerLinks((prev) => {
      if (prev.some((l) => l.source === newLink.source && l.target === newLink.target)) return prev;
      return addEdge({ ...connection, id: newLink.id }, prev).map((e) => ({
        id: e.id,
        source: e.source,
        target: e.target,
      }));
    });
  }, []);

  const handleNodeClick = (_evt: React.MouseEvent, node: Node) => {
    if (graph?.nodes.some((n) => n.id === node.id && n.type === 'clue')) {
      onToggleDisableClue(node.id);
    }
  };

  const handleTestTheory = async () => {
    if (!theorySuspectId) return;
    setIsTesting(true);
    try {
      const res = await testTheory(caseData.case_id, theorySuspectId);
      setTheoryResult(res);
    } finally {
      setIsTesting(false);
    }
  };

  const handleFindPath = async () => {
    if (!pathFrom || !pathTo) return;
    const res = await fetchCaseGraph(caseData.case_id, pathFrom, pathTo);
    setShortestPath(res.shortest_path ?? []);
  };

  return (
    <div className="animate-page-in space-y-3.5">
      {/* Compact toolbar */}
      <div className="notebook-paper flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 font-mono text-[11px]">
        <div className="flex flex-wrap items-center gap-3 text-[#261811]">
          <span className="flex items-center gap-1.5 font-bold">
            <span className="inline-block h-2 w-2 rounded-full bg-[#e8a838]" /> points to
          </span>
          <span className="flex items-center gap-1.5 font-bold">
            <span className="inline-block h-2 w-2 rounded-full bg-[#d64c3c]" /> contradicts
          </span>
          <span className="flex items-center gap-1.5 font-bold">
            <span className="inline-block h-2 w-2 rounded-full bg-[#6ba362]" /> present at
          </span>
          <span className="flex items-center gap-1.5 font-bold">
            <span className="inline-block h-2 w-2 rounded-full bg-[#60a5fa]" /> linked event
          </span>
          <span className="text-[#634636]">· Click a clue node to toggle What-If</span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            disabled={!history?.can_undo}
            onClick={onUndo}
            className="border-2 border-[#5a3b24] bg-[#ead9b6] px-2 py-0.5 font-bold text-[#261811] hover:bg-white disabled:opacity-40"
          >
            ↶ Undo
          </button>
          <button
            type="button"
            disabled={!history?.can_redo}
            onClick={onRedo}
            className="border-2 border-[#5a3b24] bg-[#ead9b6] px-2 py-0.5 font-bold text-[#261811] hover:bg-white disabled:opacity-40"
          >
            ↷ Redo
          </button>
          <button
            type="button"
            onClick={() => graph && setNodes(layoutGraphNodes(graph, disabledSet, pathSet))}
            className="border-2 border-[#5a3b24] bg-[#ead9b6] px-2 py-0.5 font-bold text-[#261811] hover:bg-white"
          >
            Reset Layout
          </button>
          {playerLinks.length > 0 && (
            <button
              type="button"
              onClick={() => setPlayerLinks([])}
              className="border-2 border-rose-700 bg-rose-100 px-2 py-0.5 font-bold text-rose-900 hover:bg-rose-200"
            >
              Clear Threads
            </button>
          )}
        </div>
      </div>

      {/* Live What-If banner when any clue is toggled */}
      {whatIfResult && disabledClueIds.length > 0 && (
        <div className="animate-card-pop border-2 border-[#6d3cd4] bg-[#26193f] px-4 py-2 font-mono text-xs text-[#f5f3ff]">
          <strong>What-If Active:</strong> Disabled{' '}
          <span className="text-[#f5cb73]">{disabledClueIds.join(', ')}</span> → Status:{' '}
          <span className="uppercase text-[#f5cb73]">{whatIfResult.original_status}</span> →{' '}
          <span
            className={`font-bold uppercase ${
              whatIfResult.status_changed ? 'text-rose-400' : 'text-emerald-400'
            }`}
          >
            {whatIfResult.new_status}
          </span>{' '}
          ({whatIfResult.new_solutions.length} surviving suspect
          {whatIfResult.new_solutions.length === 1 ? '' : 's'})
        </div>
      )}

      {/* Corkboard Graph Canvas */}
      <div className="corkboard-surface h-[410px] w-full border-[3px] border-[#261309] shadow-dossier">
        <ReactFlow
          nodes={nodes}
          edges={allEdges}
          onNodesChange={onNodesChange}
          onConnect={handleConnect}
          onNodeClick={handleNodeClick}
          connectionMode={ConnectionMode.Loose}
          fitView
          proOptions={{ hideAttribution: true }}
        >
          <Background color="rgba(245, 203, 115, 0.14)" gap={24} />
          <Controls />
          <MiniMap
            style={{ backgroundColor: '#1b120e', border: '1px solid #6b4028' }}
            nodeColor="#e8a838"
          />
        </ReactFlow>
      </div>

      {/* Interactive Controls: Test Theory + BFS Shortest Path */}
      <div className="grid gap-3 md:grid-cols-2">
        <section className="notebook-paper space-y-2.5 p-4">
          <h3 className="font-pixel text-lg font-bold text-[#261811]">Test My Theory</h3>
          <div className="flex flex-wrap gap-2">
            <select
              value={theorySuspectId}
              onChange={(e) => setTheorySuspectId(e.target.value)}
              className="flex-1 border-2 border-[#5a3b24] bg-[#fff9ea] px-2.5 py-1.5 font-mono text-xs font-bold text-[#261811]"
            >
              {caseData.suspects.map((s) => (
                <option key={s.suspect_id} value={s.suspect_id}>
                  {s.name} ({s.suspect_id})
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => void handleTestTheory()}
              disabled={isTesting}
              className="pixel-btn-purple px-4 py-1.5 font-pixel text-sm font-bold"
            >
              {isTesting ? 'Checking...' : 'Check'}
            </button>
          </div>
          {theoryResult && (
            <div
              className={`animate-card-pop border-2 px-3 py-2 font-mono text-xs ${
                theoryResult.verdict === 'consistent'
                  ? 'border-emerald-700 bg-emerald-100 text-emerald-950'
                  : 'border-rose-700 bg-rose-100 text-rose-950'
              }`}
            >
              <strong className="uppercase">{theoryResult.verdict}:</strong>{' '}
              {theoryResult.suspect_name} — {theoryResult.consistent_clues.length} consistent,{' '}
              {theoryResult.contradicting_clues.length} contradicting.
              {theoryResult.contradicting_clues[0] && (
                <p className="mt-1 text-[11px]">{theoryResult.contradicting_clues[0].reason}</p>
              )}
            </div>
          )}
        </section>

        <section className="notebook-paper space-y-2.5 p-4">
          <h3 className="font-pixel text-lg font-bold text-[#261811]">
            Graph Shortest Path (BFS)
          </h3>
          <div className="flex flex-wrap gap-2">
            <select
              value={pathFrom}
              onChange={(e) => setPathFrom(e.target.value)}
              className="flex-1 border-2 border-[#5a3b24] bg-[#fff9ea] px-2 py-1.5 font-mono text-[11px] font-bold text-[#261811]"
            >
              {(graph?.nodes ?? []).map((n) => (
                <option key={n.id} value={n.id}>
                  {n.type}: {n.id}
                </option>
              ))}
            </select>
            <select
              value={pathTo}
              onChange={(e) => setPathTo(e.target.value)}
              className="flex-1 border-2 border-[#5a3b24] bg-[#fff9ea] px-2 py-1.5 font-mono text-[11px] font-bold text-[#261811]"
            >
              {(graph?.nodes ?? []).map((n) => (
                <option key={n.id} value={n.id}>
                  {n.type}: {n.id}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => void handleFindPath()}
              className="border-2 border-[#3d2316] bg-[#ead9b6] px-3 py-1.5 font-pixel text-sm font-bold text-[#261811] hover:bg-white"
            >
              Trace
            </button>
          </div>
          {shortestPath.length > 0 && (
            <div className="animate-card-pop border border-[#5b21b6] bg-[#ede9fe] px-2.5 py-1.5 font-mono text-[11px] font-bold text-[#2e1065]">
              Path ({shortestPath.length - 1} hops): {shortestPath.join(' → ')}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
