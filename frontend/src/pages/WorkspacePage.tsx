import { useEffect, useState } from 'react';
import { MagnifyingGlassBadge } from '../components/IndieProps';
import { MODE_LABELS } from '../components/IntroVideoPlayer';
import { ChartsTab } from '../components/tabs/ChartsTab';
import { CluesTab } from '../components/tabs/CluesTab';
import { EvidenceBoardTab } from '../components/tabs/EvidenceBoardTab';
import { SolverTab } from '../components/tabs/SolverTab';
import { SuspectsTab } from '../components/tabs/SuspectsTab';
import { TimelineTab } from '../components/tabs/TimelineTab';
import type { AccusationResult, CaseData, GameMode } from '../types/case';

type WorkspaceTabId = 'suspects' | 'clues' | 'timeline' | 'solver' | 'board' | 'charts';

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
  const [activeTab, setActiveTab] = useState<WorkspaceTabId>('timeline');

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) {
        return;
      }
      if (event.key === '1') setActiveTab('timeline');
      if (event.key === '2') setActiveTab('clues');
      if (event.key === '3') setActiveTab('suspects');
      if (event.key === '4') setActiveTab('solver');
      if (event.key === '5') setActiveTab('board');
      if (event.key === '6') setActiveTab('charts');
    };

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const tabs: { id: WorkspaceTabId; keyHint: string; label: string; count?: number }[] = [
    { id: 'timeline', keyHint: '1', label: 'Timeline', count: caseData.timeline.length },
    { id: 'clues', keyHint: '2', label: 'Clues', count: caseData.clues.length },
    { id: 'suspects', keyHint: '3', label: 'Suspects', count: caseData.suspects.length },
    { id: 'solver', keyHint: '4', label: 'Solver' },
    { id: 'board', keyHint: '5', label: 'Board' },
    { id: 'charts', keyHint: '6', label: 'Charts' },
  ];

  return (
    <div className="relative min-h-screen px-4 py-5 text-parchment-200 sm:px-8">
      <header className="wood-hud relative z-10 mx-auto max-w-5xl px-5 py-3.5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3.5">
            <button
              type="button"
              onClick={onBackHome}
              className="border-2 border-espresso-950 bg-wood-400 px-3 py-1.5 font-mono text-xs font-bold uppercase tracking-wider text-parchment-100 shadow-brassBtn transition hover:brightness-110 active:translate-y-px"
            >
              &lt; Desk
            </button>

            <MagnifyingGlassBadge />

            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="text-lg font-black tracking-tight text-parchment-100 sm:text-xl">
                  {caseData.title}
                </h1>
                <span className="border border-brass-500/60 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-brass-300">
                  FILE // {caseData.case_id}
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

      <main className="relative z-10 mx-auto max-w-5xl py-7">
        {error && (
          <div
            role="alert"
            className="mb-6 border-2 border-crimson-500 bg-crimson-900/40 px-4 py-3 font-mono text-xs text-parchment-100"
          >
            [ERROR] {error}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div
            role="tablist"
            aria-label="Case workspace sections"
            className="inline-flex flex-wrap gap-2 border-2 border-wood-500 bg-espresso-800 p-1.5 shadow-dossier"
          >
            {tabs.map((tab) => {
              const isSelected = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={isSelected}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-2 border-2 px-4 py-2 font-mono text-xs uppercase tracking-wider transition ${
                    isSelected
                      ? 'border-brass-300/70 bg-gradient-to-b from-brass-400 to-brass-700 font-black text-espresso-950 shadow-brassBtn'
                      : 'border-transparent font-bold text-parchment-300 hover:bg-espresso-700 hover:text-parchment-100'
                  }`}
                >
                  <span
                    className={`px-1.5 py-0.5 text-[10px] ${
                      isSelected
                        ? 'bg-espresso-950/20 font-black text-espresso-950'
                        : 'border border-wood-500 bg-espresso-900 text-brass-300'
                    }`}
                  >
                    {tab.keyHint}
                  </span>
                  <span>{tab.label}</span>
                  {tab.count !== undefined && (
                    <span
                      className={`rounded-full px-2 py-0.5 text-[11px] ${
                        isSelected
                          ? 'bg-espresso-950/20 font-black text-espresso-950'
                          : 'bg-espresso-900 text-parchment-300'
                      }`}
                    >
                      {tab.count}
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          <span className="hidden font-mono text-[11px] uppercase tracking-wider text-parchment-300/75 sm:inline">
            Keys [1-6] Switch Tabs
          </span>
        </div>

        <section className="mt-6" aria-live="polite">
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
              onOpenSuspects={() => setActiveTab('suspects')}
            />
          )}
          {activeTab === 'timeline' && <TimelineTab events={caseData.timeline} />}
          {activeTab === 'solver' && (
            <SolverTab caseId={caseData.case_id} suspects={caseData.suspects} />
          )}
          {activeTab === 'board' && <EvidenceBoardTab caseData={caseData} />}
          {activeTab === 'charts' && <ChartsTab caseId={caseData.case_id} />}
        </section>
      </main>
    </div>
  );
}
