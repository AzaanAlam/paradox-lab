import { useState } from 'react';
import type { AccusationResult, Clue, Suspect } from '../../types/case';

interface SuspectsTabProps {
  suspects: Suspect[];
  clues: Clue[];
  accusationResult: AccusationResult | null;
  isAccusing: boolean;
  accuseError: string | null;
  onAccuse: (suspectId: string) => void;
}

export function SuspectsTab({
  suspects,
  clues,
  accusationResult,
  isAccusing,
  accuseError,
  onAccuse,
}: SuspectsTabProps) {
  // Which suspect the player is about to accuse (drives the confirm dialog).
  const [confirming, setConfirming] = useState<Suspect | null>(null);

  const hasAccused = accusationResult !== null;

  const culpritName = accusationResult
    ? suspects.find((s) => s.suspect_id === accusationResult.culprit_id)?.name ??
      accusationResult.culprit_id
    : null;

  if (suspects.length === 0) {
    return (
      <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
        No suspect dossiers in this file.
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Accusation result / error panel (top of the grid) */}
      {accuseError && (
        <div
          role="alert"
          className="border-2 border-crimson-500 bg-crimson-900/40 px-4 py-3 font-mono text-xs text-parchment-100"
        >
          [ERROR] {accuseError}
        </div>
      )}

      {accusationResult && (
        <div
          className={`border-2 px-5 py-4 shadow-dossier ${
            accusationResult.correct
              ? 'border-sage-700 bg-sage-500/15'
              : 'border-crimson-500 bg-crimson-900/30'
          }`}
        >
          <div className="flex items-center gap-3">
            <span
              className={`font-mono text-xs font-bold uppercase tracking-wider ${
                accusationResult.correct ? 'text-sage-400' : 'text-crimson-500'
              }`}
            >
              {accusationResult.correct ? 'Correct' : 'Wrong'}
            </span>
            <span className="font-mono text-xs uppercase tracking-wider text-parchment-300">
              The culprit was{' '}
              <span className="font-bold text-parchment-100">
                {culpritName} ({accusationResult.culprit_id})
              </span>
            </span>
          </div>
        </div>
      )}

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

              {/* Accuse action */}
              <button
                type="button"
                onClick={() => setConfirming(suspect)}
                disabled={hasAccused || isAccusing}
                className="mt-4 border-2 border-crimson-500 bg-crimson-500/15 px-3 py-2 font-mono text-xs font-bold uppercase tracking-wider text-crimson-500 transition hover:bg-crimson-500/25 disabled:cursor-not-allowed disabled:opacity-40"
              >
                Accuse
              </button>
            </article>
          );
        })}
      </div>

      {/* Accusation confirmation dialog */}
      {confirming && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-40 flex items-center justify-center bg-black/70 p-4"
        >
          <div className="border-2 border-wood-500 bg-espresso-800 p-6 shadow-dossier max-w-md w-full">
            <h2 className="font-mono text-lg font-bold text-parchment-100">
              Accuse {confirming.name}?
            </h2>
            <p className="mt-2 font-mono text-xs uppercase tracking-wider text-crimson-500">
              This is final.
            </p>
            <div className="mt-5 flex justify-end gap-3">
              <button
                type="button"
                onClick={() => setConfirming(null)}
                disabled={isAccusing}
                className="border-2 border-wood-500 bg-espresso-900 px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider text-parchment-200 hover:border-brass-400 hover:text-brass-300 disabled:opacity-50"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={() => {
                  const target = confirming;
                  setConfirming(null);
                  onAccuse(target.suspect_id);
                }}
                disabled={isAccusing}
                className="border-2 border-crimson-500 bg-crimson-500/20 px-4 py-2 font-mono text-xs font-bold uppercase tracking-wider text-crimson-500 hover:bg-crimson-500/30 disabled:opacity-50"
              >
                {isAccusing ? 'Accusing...' : 'Confirm'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
