interface LandingPageProps {
  onNewCase: () => void;
  isLoading: boolean;
  error: string | null;
}

export function LandingPage({ onNewCase, isLoading, error }: LandingPageProps) {
  return (
    <div className="relative flex min-h-screen flex-col items-center justify-center overflow-hidden px-6 py-12">
      <div aria-hidden="true" className="scanlines pointer-events-none fixed inset-0 z-20 opacity-40" />

      <div className="relative z-10 w-full max-w-3xl">
        <div className="mb-3 flex items-center justify-between px-1 font-mono text-[11px] uppercase tracking-[0.2em] text-slate-400">
          <span className="inline-flex items-center gap-2">
            <span className="h-2 w-2 animate-pulse rounded-full bg-amber-400 shadow-[0_0_8px_rgba(245,158,11,0.9)]" />
            PARADOX LAB // DEDUCTION TERMINAL
          </span>
          <span className="hidden text-slate-500 sm:inline">BUILD v0.1 // NOIR ENGINE</span>
        </div>

        <main className="relative rounded-2xl border-2 border-slate-700/80 bg-obsidian-900/95 p-8 shadow-dossier backdrop-blur sm:p-12">
          {/* Corner HUD brackets */}
          <span aria-hidden="true" className="absolute left-3 top-3 h-4 w-4 border-l-2 border-t-2 border-amber-400/70" />
          <span aria-hidden="true" className="absolute right-3 top-3 h-4 w-4 border-r-2 border-t-2 border-amber-400/70" />
          <span aria-hidden="true" className="absolute bottom-3 left-3 h-4 w-4 border-b-2 border-l-2 border-amber-400/70" />
          <span aria-hidden="true" className="absolute bottom-3 right-3 h-4 w-4 border-b-2 border-r-2 border-amber-400/70" />

          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="inline-flex items-center gap-2 rounded border border-amber-500/40 bg-amber-500/10 px-3 py-1 font-mono text-xs uppercase tracking-widest text-amber-300">
              Case Briefing // Unsolved
            </div>
            <div className="-rotate-2 rounded border-2 border-rose-500/50 bg-rose-500/10 px-2.5 py-0.5 font-mono text-[11px] font-bold uppercase tracking-[0.18em] text-rose-300">
              Confidential
            </div>
          </div>

          <h1 className="mt-6 font-mono text-4xl font-extrabold uppercase tracking-tight text-parchment-100 sm:text-5xl">
            Paradox<span className="text-amber-400">_</span>Lab
          </h1>

          <p className="mt-4 max-w-xl text-base leading-relaxed text-parchment-300 sm:text-lg">
            Inspect suspect dossiers, pin cross-referenced clues, and reconstruct the incident
            timeline to isolate the single contradiction-free culprit.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-5">
            <button
              type="button"
              onClick={onNewCase}
              disabled={isLoading}
              className="group inline-flex items-center gap-3 rounded-xl border-2 border-amber-300/60 border-b-4 border-b-amber-700 bg-amber-500 px-7 py-3.5 font-mono text-sm font-bold uppercase tracking-wider text-obsidian-950 shadow-glowAmber transition-all hover:bg-amber-400 active:translate-y-0.5 active:border-b-2 focus:outline-none focus:ring-2 focus:ring-amber-400 focus:ring-offset-2 focus:ring-offset-obsidian-900 disabled:cursor-not-allowed disabled:opacity-60"
            >
              <svg
                aria-hidden="true"
                viewBox="0 0 16 16"
                fill="currentColor"
                className="h-4 w-4 transition-transform group-hover:translate-x-0.5"
              >
                <path d="M4 2.5v11l9-5.5-9-5.5z" />
              </svg>
              <span>{isLoading ? 'Loading File...' : 'New Case'}</span>
            </button>

            <div className="rounded-lg border border-slate-800 bg-obsidian-950/80 px-3.5 py-2 font-mono text-xs text-slate-400">
              NEXT DOSSIER: <span className="text-cyan-300">case_001</span>
            </div>
          </div>

          {error && (
            <div
              role="alert"
              className="mt-6 rounded-lg border border-rose-500/50 bg-rose-500/10 px-4 py-3 font-mono text-xs text-rose-200"
            >
              [ERROR] {error}
            </div>
          )}

          <div className="mt-10 grid gap-3 border-t border-slate-800 pt-6 sm:grid-cols-3">
            <div className="rounded-lg border border-slate-800/90 bg-obsidian-950/75 p-3.5">
              <p className="font-mono text-[11px] uppercase tracking-wider text-amber-400">
                01 // Suspects
              </p>
              <p className="mt-1 text-xs text-slate-300">Inspect profiles &amp; clue links</p>
            </div>
            <div className="rounded-lg border border-slate-800/90 bg-obsidian-950/75 p-3.5">
              <p className="font-mono text-[11px] uppercase tracking-wider text-cyan-300">
                02 // Clues
              </p>
              <p className="mt-1 text-xs text-slate-300">Pin statements &amp; alibis</p>
            </div>
            <div className="rounded-lg border border-slate-800/90 bg-obsidian-950/75 p-3.5">
              <p className="font-mono text-[11px] uppercase tracking-wider text-emerald-300">
                03 // Timeline
              </p>
              <p className="mt-1 text-xs text-slate-300">Trace incident chronology</p>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}
