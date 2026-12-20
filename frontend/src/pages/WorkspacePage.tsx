import { useEffect, useState } from 'react';
import { redoWhatIf, runWhatIf, undoWhatIf } from '../api/caseApi';
import { MagnifyingGlassBadge } from '../components/IndieProps';
import { MODE_LABELS } from '../components/IntroVideoPlayer';
import { CaseFileTab } from '../components/tabs/CaseFileTab';
import { ChartsTab } from '../components/tabs/ChartsTab';
import { CluesTab } from '../components/tabs/CluesTab';
import { EvidenceBoardTab } from '../components/tabs/EvidenceBoardTab';
import { SolverTab } from '../components/tabs/SolverTab';
import { SuspectsTab } from '../components/tabs/SuspectsTab';
import { TimelineTab } from '../components/tabs/TimelineTab';
import type {
  AccusationResult,
  CaseData,
  GameMode,
  HistoryResponse,
  WhatIfResponse,
} from '../types/case';

type WorkspaceTabId = 'case' | 'suspects' | 'clues' | 'timeline' | 'board' | 'solver' | 'charts';

interface WorkspacePageProps {
  caseData: CaseData;
  mode?: GameMode | null;
  onBackHome: () => void;
  onReplayIntro?: () => void;
  onReloadCase: () => void;
  isReloading: boolean;
  error: string | null;
  accusationResult: AccusationResult | null;
  isAccusing: boolean;
  accuseError: string | null;
  onAccuse: (suspectId: string) => void;
}

function RailIcon({ id }: { id: WorkspaceTabId }) {
  const props = {
    viewBox: '0 0 24 24',
    className: 'h-5 w-5 shrink-0',
    fill: 'none',
    stroke: 'currentColor',
    strokeWidth: 2,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
  };
  switch (id) {
    case 'case':
      return (
        <svg {...props}>
          <path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z" />
        </svg>
      );
    case 'suspects':
      return (
        <svg {...props}>
          <circle cx="10" cy="8" r="3.5" />
          <path d="M4 19a6 6 0 0 1 12 0" />
          <circle cx="18" cy="9" r="2" />
        </svg>
      );
    case 'clues':
      return (
        <svg {...props}>
          <circle cx="11" cy="11" r="6" />
          <path d="m20 20-4.2-4.2" />
        </svg>
      );
    case 'timeline':
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="8" />
          <path d="M12 8v4l3 2" />
        </svg>
      );
    case 'board':
      return (
        <svg {...props}>
          <circle cx="12" cy="5" r="2.5" />
          <circle cx="6" cy="18" r="2.5" />
          <circle cx="18" cy="18" r="2.5" />
          <path d="M10.7 7.1 7.2 15.8M13.3 7.1l3.5 8.7M8.5 18h7" />
        </svg>
      );
    case 'solver':
      return (
        <svg {...props}>
          <path d="M12 3v4M5 10l4 2M19 10l-4 2M12 13v8M7 21h10" />
          <circle cx="12" cy="10" r="3" />
        </svg>
      );
    case 'charts':
      return (
        <svg {...props}>
          <path d="M4 20V10M10 20V4M16 20v-7M20 20H3" />
        </svg>
      );
  }
}

export function WorkspacePage({
  caseData,
  mode,
  onBackHome,
  onReplayIntro,
  onReloadCase,
  isReloading,
  error,
  accusationResult,
  isAccusing,
  accuseError,
  onAccuse,
}: WorkspacePageProps) {
  const [activeTab, setActiveTab] = useState<WorkspaceTabId>('case');
  const [inspectedClues, setInspectedClues] = useState<string[]>([]);
  const [disabledClueIds, setDisabledClueIds] = useState<string[]>([]);
  const [whatIfResult, setWhatIfResult] = useState<WhatIfResponse | null>(null);
  const [history, setHistory] = useState<HistoryResponse | null>(null);

  useEffect(() => {
    setInspectedClues([]);
    setDisabledClueIds([]);
    setWhatIfResult(null);
    setHistory(null);
    setActiveTab('case');
  }, [caseData.case_id]);

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement || event.target instanceof HTMLSelectElement) {
        return;
      }
      const keyMap: Record<string, WorkspaceTabId> = {
        '1': 'case',
        '2': 'suspects',
        '3': 'clues',
        '4': 'timeline',
        '5': 'board',
        '6': 'solver',
        '7': 'charts',
      };
      if (keyMap[event.key]) setActiveTab(keyMap[event.key]);
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const handleToggleDisableClue = async (clueId: string) => {
    const nextDisabled = disabledClueIds.includes(clueId)
      ? disabledClueIds.filter((id) => id !== clueId)
      : [...disabledClueIds, clueId];
    setDisabledClueIds(nextDisabled);
    try {
      const res = await runWhatIf(caseData.case_id, nextDisabled, 'dfs', false);
      setWhatIfResult(res);
      setHistory(res.history);
    } catch {
      // Keep local toggle even if API fails briefly.
    }
  };

  const handleUndo = async () => {
    try {
      const h = await undoWhatIf(caseData.case_id);
      setHistory(h);
      const ids = h.current?.disabled_clue_ids ?? [];
      setDisabledClueIds(ids);
      const res = await runWhatIf(caseData.case_id, ids, 'dfs', false);
      setWhatIfResult(res);
    } catch {
      // Ignore transient errors.
    }
  };

  const handleRedo = async () => {
    try {
      const h = await redoWhatIf(caseData.case_id);
      setHistory(h);
      const ids = h.current?.disabled_clue_ids ?? [];
      setDisabledClueIds(ids);
      const res = await runWhatIf(caseData.case_id, ids, 'dfs', false);
      setWhatIfResult(res);
    } catch {
      // Ignore transient errors.
    }
  };

  const handleInspectClue = (clueId: string) => {
    setInspectedClues((prev) => (prev.includes(clueId) ? prev : [...prev, clueId]));
  };

  const tabs: Array<{ id: WorkspaceTabId; keyHint: string; label: string; count?: number }> = [
    { id: 'case', keyHint: '1', label: 'Case File' },
    { id: 'suspects', keyHint: '2', label: 'Suspects', count: caseData.suspects.length },
    { id: 'clues', keyHint: '3', label: 'Clues', count: caseData.clues.length },
    { id: 'timeline', keyHint: '4', label: 'Timeline', count: caseData.timeline.length },
    { id: 'board', keyHint: '5', label: 'Board' },
    { id: 'solver', keyHint: '6', label: 'AI Lab' },
    { id: 'charts', keyHint: '7', label: 'Metrics' },
  ];

  return (
    <div className="relative min-h-screen overflow-x-hidden px-3 py-4 text-parchment-200 sm:px-6">
      {/* Subtle desk backdrop linking visually to the Landing Page */}
      <img
        src="/landing-scene.jpg"
        alt=""
        aria-hidden="true"
        draggable={false}
        className="pixelated-art pointer-events-none fixed inset-0 h-full w-full object-cover opacity-25 blur-[1px]"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none fixed inset-0 bg-gradient-to-b from-[#140d0a]/80 via-[#1a110c]/88 to-[#110a07]/95"
      />

      {/* Top Wood Header Bar */}
      <header className="wood-hud relative z-10 mx-auto max-w-6xl px-4 py-2.5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={onBackHome}
              className="border-2 border-espresso-950 bg-wood-400 px-3 py-1 font-pixel text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn hover:brightness-110"
            >
              ‹ Desk
            </button>
            <MagnifyingGlassBadge />
            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="font-pixel text-lg font-bold leading-tight text-parchment-100 sm:text-xl">
                  {caseData.title}
                </h1>
                <span className="border border-brass-500/60 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-brass-300">
                  FILE // {caseData.case_id} · Keys [1–7]
                </span>
                {mode && (
                  <span className="border border-crimson-500/70 bg-crimson-900/50 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-parchment-100">
                    {MODE_LABELS[mode]}
                  </span>
                )}
              </div>
              <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-parchment-300">
                Active Investigation Board
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            {onReplayIntro && (
              <button
                type="button"
                onClick={onReplayIntro}
                className="border-2 border-espresso-950 bg-wood-500 px-3 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-px"
              >
                Replay Intro
              </button>
            )}
            <button
              type="button"
              onClick={onReloadCase}
              disabled={isReloading}
              className="border-2 border-espresso-950 bg-wood-400 px-3.5 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-px disabled:opacity-50"
            >
              {isReloading ? 'Syncing...' : 'Reload'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Notebook + Vertical Left Icon Rail (Screenshot 2 inspired) */}
      <main className="relative z-10 mx-auto mt-5 max-w-6xl">
        {error && (
          <div role="alert" className="mb-4 border-2 border-rose-500 bg-rose-950/70 px-4 py-2 font-mono text-xs text-rose-100">
            [ERROR] {error}
          </div>
        )}

        <div className="grid gap-4 lg:grid-cols-[172px_1fr]">
          {/* Vertical Icon Tab Rail */}
          <nav
            role="tablist"
            aria-label="Case sections"
            className="flex gap-2 overflow-x-auto pb-1 lg:flex-col lg:overflow-visible lg:pb-0"
          >
            {tabs.map((tab) => {
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setActiveTab(tab.id)}
                  className={`rail-tab flex shrink-0 items-center justify-between gap-2 px-3 py-2.5 text-left font-pixel text-sm font-bold ${
                    active
                      ? 'pixel-btn-purple text-white'
                      : 'bg-[#3c3430] text-parchment-200 hover:bg-[#4d423d]'
                  }`}
                >
                  <span className="flex items-center gap-2">
                    <RailIcon id={tab.id} />
                    <span>{tab.label}</span>
                  </span>
                  {tab.count !== undefined && (
                    <span
                      className={`rounded px-1.5 py-0.5 font-mono text-[10px] ${
                        active ? 'bg-black/25 text-white' : 'bg-black/30 text-brass-300'
                      }`}
                    >
                      {tab.count}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Leather-bound Open Notebook Frame */}
          <section className="notebook-cover min-w-0 p-2.5 sm:p-3.5" aria-live="polite">
            {activeTab === 'case' && (
              <CaseFileTab
                caseData={caseData}
                inspectedClueCount={inspectedClues.length}
                disabledClueCount={disabledClueIds.length}
                onNavigate={(t) => setActiveTab(t)}
              />
            )}
            {activeTab === 'suspects' && (
              <SuspectsTab
                caseId={caseData.case_id}
                suspects={caseData.suspects}
                clues={caseData.clues}
                accusationResult={accusationResult}
                isAccusing={isAccusing}
                accuseError={accuseError}
                onAccuse={onAccuse}
              />
            )}
            {activeTab === 'clues' && (
              <CluesTab
                clues={caseData.clues}
                suspects={caseData.suspects}
                timeline={caseData.timeline}
                disabledClueIds={disabledClueIds}
                onToggleDisableClue={(id) => void handleToggleDisableClue(id)}
                onInspectClue={handleInspectClue}
                onOpenSuspects={() => setActiveTab('suspects')}
                onOpenTimeline={() => setActiveTab('timeline')}
              />
            )}
            {activeTab === 'timeline' && <TimelineTab events={caseData.timeline} />}
            {activeTab === 'board' && (
              <EvidenceBoardTab
                caseData={caseData}
                disabledClueIds={disabledClueIds}
                whatIfResult={whatIfResult}
                history={history}
                onToggleDisableClue={(id) => void handleToggleDisableClue(id)}
                onUndo={() => void handleUndo()}
                onRedo={() => void handleRedo()}
              />
            )}
            {activeTab === 'solver' && (
              <SolverTab caseId={caseData.case_id} suspects={caseData.suspects} />
            )}
            {activeTab === 'charts' && <ChartsTab caseId={caseData.case_id} />}
          </section>
        </div>
      </main>
    </div>
  );
}
