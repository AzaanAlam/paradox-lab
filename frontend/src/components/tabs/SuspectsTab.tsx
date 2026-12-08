import type { Clue, Suspect } from '../../types/case';

interface SuspectsTabProps {
  suspects: Suspect[];
  clues: Clue[];
}

export function SuspectsTab({ suspects, clues }: SuspectsTabProps) {
  if (suspects.length === 0) {
    return (
      <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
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
            className="group relative flex flex-col justify-between border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier transition-all hover:-translate-y-0.5 hover:border-brass-400"
          >
            {/* Crimson corkboard pushpin */}
            <span
              aria-hidden="true"
              className="absolute right-4 top-4 h-3 w-3 rounded-full border border-crimson-900 bg-crimson-500 shadow-sm"
            />

            <div>
              <div className="flex items-center gap-4">
                <div className="relative flex h-14 w-14 shrink-0 items-center justify-center border-2 border-wood-500 bg-parchment-300 font-mono text-xl font-black text-parchment-900">
                  <svg
                    aria-hidden="true"
                    viewBox="0 0 24 24"
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="1.5"
                    className="absolute inset-0 h-full w-full p-2 text-wood-600/30"
                  >
                    <circle cx="12" cy="8" r="4" />
                    <path d="M4 20c1.5-4 5-6 8-6s6.5 2 8 6" />
                  </svg>
                  <span className="relative z-10">{initial}</span>
                </div>

                <div className="min-w-0">
                  <span className="inline-block border border-wood-500 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] uppercase tracking-wider text-brass-300">
                    ID // {suspect.suspect_id}
                  </span>
                  <h3 className="mt-1.5 truncate text-lg font-extrabold text-parchment-100">
                    {suspect.name}
                  </h3>
                </div>
              </div>

              <div className="mt-4 flex items-center justify-between border border-wood-600 bg-espresso-900 px-3 py-2 font-mono text-xs">
                <span className="uppercase tracking-wider text-parchment-300">Clue Links</span>
                <span className="font-bold text-brass-400">{linkedClues.length}</span>
              </div>
            </div>

            <div className="mt-4 border-t border-wood-600 pt-3">
              <p className="font-mono text-[11px] uppercase tracking-widest text-parchment-300">
                Tagged Evidence
              </p>
              {linkedClues.length > 0 ? (
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {linkedClues.map((clue) => (
                    <span
                      key={clue.clue_id}
                      className="border border-brass-500/60 bg-brass-500/15 px-2 py-0.5 font-mono text-xs font-bold text-brass-300"
                    >
                      #{clue.clue_id}
                    </span>
                  ))}
                </div>
              ) : (
                <p className="mt-2 font-mono text-xs text-parchment-300/60">None logged</p>
              )}
            </div>
          </article>
        );
      })}
    </div>
  );
}
