import { useEffect, useState } from 'react';
import { CluesTab } from '../components/tabs/CluesTab';
import { SuspectsTab } from '../components/tabs/SuspectsTab';
import { TimelineTab } from '../components/tabs/TimelineTab';
import type { CaseData } from '../types/case';

type WorkspaceTabId = 'suspects' | 'clues' | 'timeline';

interface WorkspacePageProps {
  caseData: CaseData;
  onBackHome: () => void;
  onReloadCase: () => void;
  isReloading: boolean;
  error: string | null;
}

export function WorkspacePage({
  caseData,
  onBackHome,
  onReloadCase,
  isReloading,
  error,
}: WorkspacePageProps) {
  const [activeTab, setActiveTab] = useState<WorkspaceTabId>('suspects');

  useEffect(() => {
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) {
        return;
      }
      if (event.key === '1') setActiveTab('suspects');
      if (event.key === '2') setActiveTab('clues');
      if (event.key === '3') setActiveTab('timeline');
    };

    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const tabs: { id: WorkspaceTabId; keyHint: string; label: string; count: number }[] = [
    { id: 'suspects', keyHint: '1', label: 'Suspects', count: caseData.suspects.length },
    { id: 'clues', keyHint: '2', label: 'Clues', count: caseData.clues.length },
    { id: 'timeline', keyHint: '3', label: 'Timeline', count: caseData.timeline.length },
  ];

  return (
    <div className="relative min-h-screen text-parchment-100">
      <div aria-hidden="true" className="scanlines pointer-events-none fixed inset-0 z-20 opacity-35" />

      <header className="relative z-10 border-b-2 border-slate-800 bg-obsidian-900/90 backdrop-blur">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-4 px-6 py-4">
          <div className="flex items-center gap-3.5">
            <button
              type="button"
              onClick={onBackHome}
              className="rounded-lg border border-slate-700 border-b-2 border-b-slate-950 bg-obsidian-800 px-3 py-1.5 font-mono text-xs font-semibold uppercase tracking-wider text-slate-200 transition hover:border-amber-500/50 hover:text-amber-300 active:translate-y-px"
            >
              &lt; Menu
            </button>

            <div>
              <div className="flex flex-wrap items-center gap-2.5">
                <h1 className="font-mono text-lg font-bold tracking-tight text-parchment-100 sm:text-xl">
                  {caseData.title}
                </h1>
                <span className="rounded border border-amber-500/40 bg-amber-500/10 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-amber-300">
                  FILE // {caseData.case_id}
                </span>
              </div>
              <p className="font-mono text-[11px] uppercase tracking-[0.18em] text-slate-400">
                Active Investigation Board
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onReloadCase}
            disabled={isReloading}
            className="rounded-lg border border-slate-700 border-b-2 border-b-slate-950 bg-obsidian-800 px-3.5 py-1.5 font-mono text-xs font-semibold uppercase tracking-wider text-slate-200 transition hover:border-cyan-400/50 hover:text-cyan-300 active:translate-y-px disabled:opacity-50"
          >
            {isReloading ? 'Syncing...' : 'Reload'}
          </button>
        </div>
      </header>

      <main className="relative z-10 mx-auto max-w-5xl px-6 py-8">
        {error && (
          <div
            role="alert"
            className="mb-6 rounded-lg border border-rose-500/50 bg-rose-500/10 px-4 py-3 font-mono text-xs text-rose-200"
          >
            [ERROR] {error}
          </div>
        )}

        <div className="flex flex-wrap items-center justify-between gap-4">
          <div
            role="tablist"
            aria-label="Case workspace sections"
            className="inline-flex flex-wrap gap-2 rounded-xl border-2 border-slate-800 bg-obsidian-900 p-1.5 shadow-dossier"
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
                  className={`flex items-center gap-2 rounded-lg border px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider transition ${
                    isSelected
                      ? 'border-amber-300/60 border-b-2 border-b-amber-700 bg-amber-500 text-obsidian-950 shadow-sm'
                      : 'border-transparent text-slate-300 hover:bg-obsidian-800 hover:text-parchment-100'
                  }`}
                >
                  <span
                    className={`rounded px-1.5 py-0.5 text-[10px] ${
                      isSelected
                        ? 'bg-obsidian-950/20 text-obsidian-950'
                        : 'border border-slate-700 bg-obsidian-950 text-slate-400'
                    }`}
                  >
                    {tab.keyHint}
                  </span>
                  <span>{tab.label}</span>
                  <span
                    className={`rounded-full px-2 py-0.5 text-[11px] ${
                      isSelected
                        ? 'bg-obsidian-950/20 text-obsidian-950'
                        : 'bg-obsidian-800 text-slate-400'
                    }`}
                  >
                    {tab.count}
                  </span>
                </button>
              );
            })}
          </div>

          <span className="hidden font-mono text-[11px] uppercase tracking-wider text-slate-500 sm:inline">
            Keys [1-3] Switch Tabs
          </span>
        </div>

        <section className="mt-6" aria-live="polite">
          {activeTab === 'suspects' && (
            <SuspectsTab suspects={caseData.suspects} clues={caseData.clues} />
          )}
          {activeTab === 'clues' && (
            <CluesTab clues={caseData.clues} suspects={caseData.suspects} />
          )}
          {activeTab === 'timeline' && <TimelineTab events={caseData.timeline} />}
        </section>
      </main>
    </div>
  );
}
