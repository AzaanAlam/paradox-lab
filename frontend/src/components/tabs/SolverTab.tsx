import { useEffect, useMemo, useState } from 'react';
import { compareSolvers, fetchMlVsLogic, getSolverTrace } from '../../api/caseApi';
import type {
  AlgorithmChoice,
  MlVsLogicResult,
  SearchMode,
  SearchTreeNode,
  SolverCompareResult,
  SolverResult,
  Suspect,
} from '../../types/case';

interface SolverTabProps {
  caseId: string;
  suspects: Suspect[];
}

const ACTION_TONES: Record<string, string> = {
  consider: 'text-sky-300',
  reject: 'text-rose-400',
  backtrack: 'text-amber-300',
  accept: 'text-emerald-400',
};

const TREE_NODE_STYLES: Record<string, string> = {
  root: 'border-brass-400/70 bg-brass-500/15 text-brass-200',
  explored: 'border-sky-500/40 bg-sky-500/10 text-sky-200',
  valid: 'border-emerald-400 bg-emerald-500/20 text-emerald-200',
  rejected: 'border-rose-500/70 bg-rose-500/20 text-rose-200',
  backtracked: 'border-amber-400/70 bg-amber-500/15 text-amber-200',
};

const ALGO_META: Record<AlgorithmChoice, { label: string; ds: string }> = {
  dfs: { label: 'DFS (Backtracking)', ds: 'Stack (LIFO)' },
  bfs: { label: 'BFS (Level-Order)', ds: 'LinkedQueue (O(1) FIFO)' },
  best_first: { label: 'Greedy Best-First', ds: 'MinHeap h(n)' },
  astar: { label: 'A* Search (ML-Guided)', ds: 'MinHeap f(n)=g+h' },
};

function TreeNodeView({
  node,
  activeNodeId,
  visitedIds,
}: {
  node: SearchTreeNode;
  activeNodeId?: string;
  visitedIds: Set<string>;
}) {
  const isActive = activeNodeId === node.node_id;
  const isVisited = visitedIds.has(node.node_id) || node.depth === 0;
  const baseTone = TREE_NODE_STYLES[node.status] ?? TREE_NODE_STYLES.explored;

  return (
    <div
      className={`transition-all duration-300 ${isVisited ? 'opacity-100' : 'opacity-30'}`}
    >
      <div
        className={`flex items-center justify-between gap-2 border px-2.5 py-1.5 font-mono text-[11px] transition-all ${
          isActive
            ? 'animate-node-pulse border-brass-300 bg-brass-500/25 font-bold text-white'
            : baseTone
        }`}
      >
        <span className="truncate">{node.label}</span>
        <span className="shrink-0 text-[10px] uppercase opacity-75">
          {node.f !== undefined ? `f=${node.f.toFixed(1)}` : node.status}
        </span>
      </div>
      {node.children.length > 0 && (
        <div className="ml-4 mt-1.5 space-y-1.5 border-l border-wood-500/70 pl-3">
          {node.children.map((child) => (
            <TreeNodeView
              key={child.node_id}
              node={child}
              activeNodeId={activeNodeId}
              visitedIds={visitedIds}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function SolverTab({ caseId, suspects }: SolverTabProps) {
  const [algorithm, setAlgorithm] = useState<AlgorithmChoice>('astar');
  const [mode, setMode] = useState<SearchMode>('first');
  const [result, setResult] = useState<SolverResult | null>(null);
  const [comparison, setComparison] = useState<SolverCompareResult | null>(null);
  const [mlVsLogic, setMlVsLogic] = useState<MlVsLogicResult | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Playback state for animated Search Tree + Frontier stepping
  const [playIndex, setPlayIndex] = useState(0);
  const [isPlaying, setIsPlaying] = useState(false);
  const [speedMs, setSpeedMs] = useState(550);

  const nameById = useMemo(
    () => new Map(suspects.map((s) => [s.suspect_id, s.name])),
    [suspects],
  );
  const formatSuspect = (id: string) => `${nameById.get(id) ?? id} (${id})`;

  useEffect(() => {
    let active = true;
    setResult(null);
    setComparison(null);
    setPlayIndex(0);
    setIsPlaying(false);
    fetchMlVsLogic(caseId)
      .then((data) => {
        if (active) setMlVsLogic(data);
      })
      .catch(() => {
        if (active) setMlVsLogic(null);
      });
    return () => {
      active = false;
    };
  }, [caseId]);

  // Auto-advance playback timer
  useEffect(() => {
    if (!isPlaying || !result || result.trace.length === 0) return;
    if (playIndex >= result.trace.length - 1) {
      setIsPlaying(false);
      return;
    }
    const id = window.setTimeout(() => {
      setPlayIndex((prev) => Math.min(result.trace.length - 1, prev + 1));
    }, speedMs);
    return () => window.clearTimeout(id);
  }, [isPlaying, playIndex, result, speedMs]);

  const runSolver = async (selectedAlgo: AlgorithmChoice, selectedMode: SearchMode) => {
    setIsRunning(true);
    setError(null);
    setIsPlaying(false);
    try {
      const [traceData, compareData, vsData] = await Promise.all([
        getSolverTrace(caseId, selectedAlgo, selectedMode),
        compareSolvers(caseId, selectedMode),
        fetchMlVsLogic(caseId),
      ]);
      setResult(traceData);
      setComparison(compareData);
      setMlVsLogic(vsData);
      setPlayIndex(0);
      setIsPlaying(true); // Immediately animate playback!
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to run solver.');
    } finally {
      setIsRunning(false);
    }
  };

  const activeStep = result && result.trace.length > 0 ? result.trace[playIndex] : null;
  const visitedNodeIds = useMemo(() => {
    const ids = new Set<string>();
    if (!result) return ids;
    for (let i = 0; i <= playIndex && i < result.trace.length; i++) {
      const nid = result.trace[i]?.node_id;
      if (nid) ids.add(nid);
    }
    return ids;
  }, [result, playIndex]);

  return (
    <div className="animate-page-in space-y-4">
      {/* Control Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
        <div>
          <p className="font-pixel text-xl font-bold text-brass-300">AI Lab // Search &amp; Deduction</p>
          <p className="font-mono text-[10px] uppercase tracking-wider text-rose-400">
            Running the solver reveals the culprit
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={algorithm}
            onChange={(e) => {
              const next = e.target.value as AlgorithmChoice;
              setAlgorithm(next);
              if (result) void runSolver(next, mode);
            }}
            className="border-2 border-wood-500 bg-espresso-900 px-2.5 py-1.5 font-mono text-xs font-bold text-brass-300"
          >
            <option value="dfs">DFS (Stack)</option>
            <option value="bfs">BFS (LinkedQueue)</option>
            <option value="best_first">Best-First (MinHeap)</option>
            <option value="astar">A* (ML MinHeap)</option>
          </select>

          <select
            value={mode}
            onChange={(e) => {
              const next = e.target.value as SearchMode;
              setMode(next);
              if (result) void runSolver(algorithm, next);
            }}
            className="border-2 border-wood-500 bg-espresso-900 px-2.5 py-1.5 font-mono text-xs font-bold text-parchment-200"
          >
            <option value="first">Find First (shows diffs)</option>
            <option value="exhaustive">Exhaustive (all solutions)</option>
          </select>

          <button
            type="button"
            onClick={() => void runSolver(algorithm, mode)}
            disabled={isRunning}
            className="pixel-btn-purple px-4 py-1.5 font-pixel text-sm font-bold disabled:opacity-50"
          >
            {isRunning ? 'Running...' : 'Run & Animate'}
          </button>
        </div>
      </div>

      {error && (
        <div role="alert" className="border-2 border-rose-500 bg-rose-950/60 p-3 font-mono text-xs text-rose-200">
          [ERROR] {error}
        </div>
      )}

      {/* 4-Algorithm Comparison Table */}
      {comparison && (
        <section className="animate-card-pop border-2 border-wood-500 bg-espresso-800 p-4 shadow-dossier">
          <div className="mb-2 flex items-center justify-between">
            <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              4-Algorithm Arena ({comparison.mode === 'first' ? 'Find First' : 'Exhaustive'})
            </h3>
            <span className="font-mono text-[10px] uppercase text-parchment-300">
              Stack · LinkedQueue · MinHeap
            </span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full font-mono text-xs">
              <thead>
                <tr className="border-b border-wood-600 text-left uppercase text-parchment-300">
                  <th className="py-1.5 pr-3">Algorithm</th>
                  <th className="py-1.5 pr-3">Status</th>
                  <th className="py-1.5 pr-3">Solutions</th>
                  <th className="py-1.5 pr-3 text-right">States</th>
                  <th className="py-1.5 pr-3 text-right">Max Frontier</th>
                  <th className="py-1.5 text-right">Avg (ms)</th>
                </tr>
              </thead>
              <tbody>
                {comparison.rows.map((row) => (
                  <tr
                    key={row.algorithm}
                    className={`border-b border-wood-700/60 ${
                      row.key === algorithm ? 'bg-brass-500/10 text-brass-200' : 'text-parchment-100'
                    }`}
                  >
                    <td className="py-1.5 pr-3 font-bold">{row.algorithm}</td>
                    <td className="py-1.5 pr-3 uppercase">{row.status}</td>
                    <td className="py-1.5 pr-3">
                      {row.solutions.length > 0 ? row.solutions.map(formatSuspect).join(', ') : 'none'}
                    </td>
                    <td className="py-1.5 pr-3 text-right font-black">{row.states_explored}</td>
                    <td className="py-1.5 pr-3 text-right">{row.max_frontier ?? '—'}</td>
                    <td className="py-1.5 text-right">{row.runtime_ms.toFixed(4)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {/* Playback Controls + Animated Search Tree & Frontier */}
      {result && (
        <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">
          <section className="border-2 border-wood-500 bg-espresso-800/90 p-4 shadow-dossier">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-wood-600 pb-2">
              <div>
                <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
                  SearchTree Playback — {ALGO_META[algorithm].label}
                </h3>
                <p className="font-mono text-[10px] text-parchment-300/75">
                  Step {result.trace.length ? playIndex + 1 : 0} / {result.trace.length} ·{' '}
                  {ALGO_META[algorithm].ds}
                </p>
              </div>
              <div className="flex items-center gap-1.5 font-mono text-[11px]">
                <button
                  type="button"
                  onClick={() => {
                    setIsPlaying(false);
                    setPlayIndex(0);
                  }}
                  className="border border-wood-500 bg-espresso-900 px-2 py-0.5 text-parchment-200 hover:border-brass-400"
                >
                  ↺
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setIsPlaying(false);
                    setPlayIndex((p) => Math.max(0, p - 1));
                  }}
                  className="border border-wood-500 bg-espresso-900 px-2 py-0.5 text-parchment-200 hover:border-brass-400"
                >
                  ◀
                </button>
                <button
                  type="button"
                  onClick={() => {
                    if (playIndex >= result.trace.length - 1) setPlayIndex(0);
                    setIsPlaying((p) => !p);
                  }}
                  className="border border-brass-400 bg-brass-500/20 px-2.5 py-0.5 font-bold text-brass-300"
                >
                  {isPlaying ? 'Pause' : 'Play'}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setIsPlaying(false);
                    setPlayIndex((p) => Math.min(result.trace.length - 1, p + 1));
                  }}
                  className="border border-wood-500 bg-espresso-900 px-2 py-0.5 text-parchment-200 hover:border-brass-400"
                >
                  ▶
                </button>
                <select
                  value={speedMs}
                  onChange={(e) => setSpeedMs(Number(e.target.value))}
                  className="border border-wood-500 bg-espresso-900 px-1.5 py-0.5 text-[10px] text-parchment-200"
                >
                  <option value={900}>0.5x</option>
                  <option value={550}>1x</option>
                  <option value={220}>2.5x</option>
                </select>
              </div>
            </div>

            {result.trace.length > 0 && (
              <input
                type="range"
                min={0}
                max={result.trace.length - 1}
                value={playIndex}
                onChange={(e) => {
                  setIsPlaying(false);
                  setPlayIndex(Number(e.target.value));
                }}
                className="mt-2.5 w-full accent-brass-400"
              />
            )}

            <div className="mt-3 max-h-[340px] overflow-y-auto pr-1">
              {result.search_tree ? (
                <TreeNodeView
                  node={result.search_tree}
                  activeNodeId={activeStep?.node_id}
                  visitedIds={visitedNodeIds}
                />
              ) : (
                <p className="font-mono text-xs text-parchment-300">No tree recorded.</p>
              )}
            </div>
          </section>

          {/* Live Frontier + Active Trace Step */}
          <section className="space-y-3 border-2 border-wood-500 bg-espresso-800/90 p-4 shadow-dossier">
            <h3 className="border-b border-wood-600 pb-2 font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
              Live Frontier ({ALGO_META[algorithm].ds})
            </h3>

            {activeStep && (
              <div className="border border-brass-400/70 bg-espresso-900 p-3 font-mono text-xs">
                <div className="flex items-center justify-between">
                  <span className={`font-bold uppercase ${ACTION_TONES[activeStep.action] ?? ''}`}>
                    Step #{activeStep.step} · {activeStep.action}
                  </span>
                  <span className="text-parchment-200">{formatSuspect(activeStep.candidate)}</span>
                </div>
                {activeStep.reason && (
                  <p className="mt-1 text-[11px] text-parchment-300/85">{activeStep.reason}</p>
                )}
              </div>
            )}

            <div className="flex flex-wrap gap-1.5">
              {(activeStep?.frontier ?? []).length > 0 ? (
                (activeStep?.frontier ?? []).map((item, idx) => (
                  <span
                    key={`${item}-${idx}`}
                    className={`border px-2 py-1 font-mono text-[11px] transition-all ${
                      idx === 0
                        ? 'border-brass-300 bg-brass-500/25 font-bold text-brass-200'
                        : 'border-wood-600 bg-espresso-900 text-parchment-300'
                    }`}
                  >
                    {idx === 0 ? 'NEXT → ' : ''}
                    {item}
                  </span>
                ))
              ) : (
                <span className="font-mono text-xs text-parchment-300/60">Frontier empty</span>
              )}
            </div>

            <div className="max-h-[200px] space-y-1 overflow-y-auto border-t border-wood-600 pt-2">
              {result.trace.slice(0, playIndex + 1).map((step) => (
                <div
                  key={step.step}
                  className="flex items-center justify-between gap-2 bg-espresso-900/70 px-2 py-1 font-mono text-[11px]"
                >
                  <span className={`font-bold uppercase ${ACTION_TONES[step.action] ?? ''}`}>
                    #{step.step} {step.action}
                  </span>
                  <span className="truncate text-parchment-200">
                    {formatSuspect(step.candidate)}
                    {step.clue_id ? ` · ${step.clue_id}` : ''}
                  </span>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* ML vs Logic Solver Comparison */}
      <section className="border-2 border-wood-500 bg-espresso-800/90 p-4 shadow-dossier">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-wood-600 pb-2">
          <h3 className="font-mono text-xs font-bold uppercase tracking-widest text-brass-300">
            ML Ranker vs Logic Solver
          </h3>
          <span className="border border-brass-500/60 bg-brass-500/15 px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-brass-300">
            Estimate ≠ Proof
          </span>
        </div>

        {mlVsLogic ? (
          <div className="mt-3 space-y-3">
            <div
              className={`border-2 p-2.5 font-mono text-xs ${
                mlVsLogic.has_disagreement
                  ? 'animate-stamp-slam border-rose-400 bg-rose-950/60 text-rose-100'
                  : 'border-emerald-500/70 bg-emerald-950/40 text-emerald-200'
              }`}
            >
              <strong>{mlVsLogic.has_disagreement ? '⚠ DISAGREEMENT: ' : '✓ '}</strong>
              {mlVsLogic.summary}
            </div>

            <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
              {mlVsLogic.entries.map((entry) => {
                const pct = Math.round(entry.ml_score * 100);
                return (
                  <div
                    key={entry.suspect_id}
                    className={`border p-3 font-mono text-xs ${
                      entry.disagrees_with_top
                        ? 'border-rose-400 bg-rose-950/40'
                        : 'border-wood-600 bg-espresso-900'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-parchment-100">
                        #{entry.ml_rank} {entry.name}
                      </span>
                      <span className="font-black text-brass-300">{pct}%</span>
                    </div>
                    <div className="mt-2 h-2 w-full bg-espresso-950">
                      <div
                        className={`animate-bar-grow h-full ${
                          entry.logic_verdict === 'rejected' ? 'bg-rose-500' : 'bg-emerald-400'
                        }`}
                        style={{ width: `${Math.max(3, pct)}%` }}
                      />
                    </div>
                    <div className="mt-2 flex items-center justify-between text-[10px] uppercase">
                      <span
                        className={
                          entry.logic_verdict === 'rejected' ? 'text-rose-400' : 'text-emerald-400'
                        }
                      >
                        Logic: {entry.logic_verdict}
                      </span>
                      {entry.rejection_clue_id && (
                        <span className="text-parchment-300">via {entry.rejection_clue_id}</span>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ) : (
          <p className="mt-2 font-mono text-xs text-parchment-300">Loading ML vs Logic report...</p>
        )}
      </section>
    </div>
  );
}
