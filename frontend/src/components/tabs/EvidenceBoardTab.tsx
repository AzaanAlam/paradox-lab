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
import type { CaseData } from '../../types/case';

interface EvidenceBoardTabProps {
  caseData: CaseData;
}

// Player-created hypothesis links are stored in localStorage separately from
// read-only case facts coming from the backend API.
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
    if (!Array.isArray(parsed)) return [];
    return parsed.filter(
      (item): item is SavedPlayerLink =>
        typeof item?.id === 'string' &&
        typeof item?.source === 'string' &&
        typeof item?.target === 'string',
    );
  } catch {
    return [];
  }
}

function buildInitialNodes(caseData: CaseData): Node[] {
  const suspectNodes: Node[] = caseData.suspects.map((suspect, index) => ({
    id: `suspect:${suspect.suspect_id}`,
    position: { x: 40, y: 50 + index * 130 },
    sourcePosition: Position.Right,
    targetPosition: Position.Left,
    data: { label: `SUSPECT (${suspect.suspect_id})\n${suspect.name}` },
    style: {
      background: '#2b1b14',
      color: '#f6e7c8',
      border: '2px solid #b83a2d',
      borderRadius: 0,
      padding: '10px 12px',
      width: 200,
      fontFamily: 'monospace',
      fontSize: 12,
      fontWeight: 700,
      whiteSpace: 'pre-line',
    },
  }));

  const clueNodes: Node[] = caseData.clues.map((clue, index) => ({
    id: `clue:${clue.clue_id}`,
    position: { x: 340, y: 50 + index * 140 },
    sourcePosition: Position.Right,
    targetPosition: Position.Left,
    data: {
      label: `CLUE (${clue.clue_id})\n${clue.description}`,
    },
    style: {
      background: '#1b120e',
      color: '#f2e4c9',
      border: '2px solid #d99b38',
      borderRadius: 0,
      padding: '10px 12px',
      width: 240,
      fontFamily: 'monospace',
      fontSize: 11,
      whiteSpace: 'pre-line',
    },
  }));

  const timelineNodes: Node[] = caseData.timeline.map((event, index) => ({
    id: `event:${event.event_id}`,
    position: { x: 680, y: 90 + index * 140 },
    sourcePosition: Position.Right,
    targetPosition: Position.Left,
    data: {
      label: `EVENT (${event.time} // ${event.location})\n${event.description}`,
    },
    style: {
      background: '#1b120e',
      color: '#dfcba9',
      border: '2px solid #4d7c46',
      borderRadius: 0,
      padding: '10px 12px',
      width: 230,
      fontFamily: 'monospace',
      fontSize: 11,
      whiteSpace: 'pre-line',
    },
  }));

  return [...suspectNodes, ...clueNodes, ...timelineNodes];
}

function buildCaseFactEdges(caseData: CaseData): Edge[] {
  const edges: Edge[] = [];
  for (const clue of caseData.clues) {
    for (const suspectId of clue.linked_suspect_ids) {
      edges.push({
        id: `fact:${suspectId}-${clue.clue_id}`,
        source: `suspect:${suspectId}`,
        target: `clue:${clue.clue_id}`,
        label: 'case fact',
        selectable: false,
        deletable: false,
        style: { stroke: '#d99b38', strokeWidth: 2, strokeDasharray: '6 4' },
        labelStyle: { fill: '#f5cb73', fontSize: 10, fontFamily: 'monospace' },
        labelBgStyle: { fill: '#1b120e' },
      });
    }
  }
  return edges;
}

export function EvidenceBoardTab({ caseData }: EvidenceBoardTabProps) {
  const initialNodes = useMemo(() => buildInitialNodes(caseData), [caseData]);
  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);

  // Read-only edges derived straight from the backend case payload.
  const caseFactEdges = useMemo(() => buildCaseFactEdges(caseData), [caseData]);

  // Separate state + localStorage for links drawn by the player.
  const [playerLinks, setPlayerLinks] = useState<SavedPlayerLink[]>(() =>
    loadPlayerLinks(caseData.case_id),
  );

  // Re-sync nodes and saved player links if the user switches to a different case.
  useEffect(() => {
    setNodes(buildInitialNodes(caseData));
    setPlayerLinks(loadPlayerLinks(caseData.case_id));
  }, [caseData, setNodes]);

  useEffect(() => {
    try {
      window.localStorage.setItem(
        storageKeyForCase(caseData.case_id),
        JSON.stringify(playerLinks),
      );
    } catch {
      // Ignore storage quota errors in restricted browser contexts.
    }
  }, [caseData.case_id, playerLinks]);

  const playerEdges: Edge[] = useMemo(
    () =>
      playerLinks.map((link) => ({
        id: link.id,
        source: link.source,
        target: link.target,
        label: 'player link',
        animated: true,
        style: { stroke: '#d64c3c', strokeWidth: 2.5 },
        labelStyle: { fill: '#f6e7c8', fontSize: 10, fontFamily: 'monospace' },
        labelBgStyle: { fill: '#591610' },
        markerEnd: { type: MarkerType.ArrowClosed, color: '#d64c3c' },
      })),
    [playerLinks],
  );

  // Combine both layers strictly for display; mutations only touch `playerLinks`.
  const allEdges = useMemo(
    () => [...caseFactEdges, ...playerEdges],
    [caseFactEdges, playerEdges],
  );

  const handleConnect = useCallback((connection: Connection) => {
    if (!connection.source || !connection.target) return;
    if (connection.source === connection.target) return;

    const newLink: SavedPlayerLink = {
      id: `player:${connection.source}->${connection.target}`,
      source: connection.source,
      target: connection.target,
    };

    setPlayerLinks((prev) => {
      const exists = prev.some(
        (item) => item.source === newLink.source && item.target === newLink.target,
      );
      if (exists) return prev;

      // Reuse React Flow's addEdge helper to keep edge creation consistent.
      const added = addEdge(
        { ...connection, id: newLink.id },
        prev.map((item) => ({ id: item.id, source: item.source, target: item.target })),
      );
      return added.map((edge) => ({
        id: edge.id,
        source: edge.source,
        target: edge.target,
      }));
    });
  }, []);

  const handleRemovePlayerLink = (linkId: string) => {
    setPlayerLinks((prev) => prev.filter((item) => item.id !== linkId));
  };

  const handleClearPlayerLinks = () => {
    setPlayerLinks([]);
  };

  const handleResetLayout = () => {
    setNodes(buildInitialNodes(caseData));
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3 border-2 border-wood-500 bg-espresso-800 px-4 py-3 font-mono text-xs text-parchment-200">
        <div className="flex flex-wrap items-center gap-4">
          <span className="flex items-center gap-2">
            <span className="inline-block h-0.5 w-6 border-t-2 border-dashed border-brass-400" />
            <span>Case Facts ({caseFactEdges.length}) — read-only</span>
          </span>
          <span className="flex items-center gap-2">
            <span className="inline-block h-0.5 w-6 bg-crimson-400" />
            <span>Your Links ({playerLinks.length}) — saved separately</span>
          </span>
        </div>

        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={handleResetLayout}
            className="border border-wood-500 bg-espresso-900 px-2.5 py-1 text-[11px] font-bold uppercase tracking-wider text-parchment-200 hover:border-brass-400"
          >
            Reset Layout
          </button>
          <button
            type="button"
            onClick={handleClearPlayerLinks}
            disabled={playerLinks.length === 0}
            className="border border-crimson-700 bg-crimson-900/40 px-2.5 py-1 text-[11px] font-bold uppercase tracking-wider text-parchment-100 hover:border-crimson-400 disabled:opacity-40"
          >
            Clear My Links
          </button>
        </div>
      </div>

      <div className="h-[480px] w-full border-2 border-wood-500 bg-espresso-950 shadow-dossier">
        <ReactFlow
          nodes={nodes}
          edges={allEdges}
          onNodesChange={onNodesChange}
          onConnect={handleConnect}
          connectionMode={ConnectionMode.Loose}
          fitView
          proOptions={{ hideAttribution: true }}
        >
          <Background color="#4a2c1d" gap={24} />
          <Controls />
          <MiniMap
            style={{ backgroundColor: '#1b120e', border: '1px solid #6b4028' }}
            nodeColor="#d99b38"
          />
        </ReactFlow>
      </div>

      <section
        aria-label="Player-created links"
        className="border-2 border-wood-500 bg-espresso-800 p-4 font-mono text-xs shadow-dossier"
      >
        <p className="text-[11px] font-bold uppercase tracking-widest text-brass-300">
          Your Corkboard Links (Stored Locally)
        </p>
        {playerLinks.length === 0 ? (
          <p className="mt-2 text-parchment-300/75">
            Drag any node to rearrange, or drag from a node handle to another node to create your
            own hypothesis link. Case facts remain unchanged.
          </p>
        ) : (
          <ul className="mt-3 flex flex-wrap gap-2">
            {playerLinks.map((link) => (
              <li
                key={link.id}
                className="flex items-center gap-2 border border-crimson-500/70 bg-crimson-900/30 px-2.5 py-1 text-parchment-100"
              >
                <span>
                  {link.source} → {link.target}
                </span>
                <button
                  type="button"
                  onClick={() => handleRemovePlayerLink(link.id)}
                  aria-label={`Remove link from ${link.source} to ${link.target}`}
                  className="font-bold text-crimson-400 hover:text-parchment-100"
                >
                  ×
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
