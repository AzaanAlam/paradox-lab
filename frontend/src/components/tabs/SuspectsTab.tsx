import type { Clue, Suspect } from '../../types/case';

interface SuspectsTabProps {
  suspects: Suspect[];
  clues: Clue[];
}

export function SuspectsTab({ suspects, clues }: SuspectsTabProps) {
  if (suspects.length === 0) {
    return (
      <div className="rounded-xl border-2 border-dashed border-slate-800 bg-obsidian-900/70 p-8 text-center font-mono text-xs uppercase tracking-wider text-slate-400">
        No suspect dossiers in this file.
      </div>
    );
  }

  return (
    <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
      {suspects.map((suspect) => {
        const linkedClues = clues.filter((clue) =>
          clue.linked_suspect_ids.includes(suspect.suspect_id),
        );
        const initial = suspect.name.slice(0, 1).toUpperCase();

        return (
          <article
            key={suspect.suspect_id}
            className="group relative flex flex-col justify-between rounded-xl border-2 border-slate-800 bg-obsidian-900/95 p-5 shadow-dossier transition-all hover:-translate-y-0.5 hover:border-amber-500/50"
          >
            {/* Board pushpin */}
            <span
              aria-hidden="true"
              className="absolute right-4 top-4 h-2.5 w-2.5 rounded-full border border-amber-200/70 bg-amber-400 shadow-[0_0_8px_rgba(245,158,11,0.8)]"
            />

            <div>
              <div className="flex items-center gap-4">
                <div className="relative flex h-14 w-14 shrink-0 items-center justify-center rounded-lg border-2 border-slate-700 bg-obsidian-950 font-mono text-xl font-bold text-amber-300">
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.5"
                    className="absolute inset-0 h-full w-full p-2 text-slate-700/70"
                  >
                    <circle cx="12" cy="8" r="4" />
                    <path d="M4 20c1.5-4 5-6 8-6s6.5 2 8 6" />
                  </svg>
                  <span className="relative z-10">{initial}</span>
                </div>

                <div className="min-w-0">
                  <span className="inline-block rounded border border-slate-700 bg-obsidian-800 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-slate-300">
                    ID // {suspect.suspect_id}
                  </span>
                  <h3 className="mt-1.5 truncate font-mono text-lg font-bold text-parchment-100">
                    {suspect.name}
                  </h3>
                </div>
              </div>

              <div className="mt-4 flex items-center justify-between rounded-lg border border-slate-800/90 bg-obsidian-950/70 px-3 py-2 font-mono text-xs">
                <span className="uppercase tracking-wider text-slate-400">Clue Links</span>
                <span className="font-bold text-amber-300">{linkedClues.length}</span>
              </div>
            </div>

            <div className="mt-4 border-t border-slate-800/80 pt-3">
              <p className="font-mono text-[11px] uppercase tracking-widest text-slate-400">
                Tagged Evidence
              </p>
              {linkedClues.length > 0 ? (
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {linkedClues.map((clue) => (
                    <span
                      key={clue.clue_id}
                      className="rounded border border-cyan-500/30 bg-cyan-500/10 px-2 py-0.5 font-mono text-xs text-cyan-300"
                    >
                      #{clue.clue_id}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="mt-2 font-mono text-xs text-slate-500">None logged</p>
              )}
            </div>
          </article>
        );
      })}
    </div>
  );
}
