import { useState } from 'react';
import type { Clue, Suspect } from '../../types/case';

interface CluesTabProps {
  clues: Clue[];
  suspects: Suspect[];
  onOpenSuspects: () => void;
}

// Reliability categories and their dark-theme label styling.
const RELIABILITY_TONES: Record<string, { label: string; className: string }> = {
  verified: { label: 'VERIFIED', className: 'border-sage-700 bg-sage-500/20 text-sage-400' },
  uncertain: { label: 'UNCERTAIN', className: 'border-brass-500 bg-brass-500/20 text-brass-300' },
  contradiction: {
    label: 'CONTRADICTION',
    className: 'border-crimson-500 bg-crimson-500/20 text-crimson-500',
  },
};

function reliabilityInfo(reliability?: string) {
  const key = (reliability ?? '').trim().toLowerCase();
  return (
    RELIABILITY_TONES[key] ?? {
      label: 'UNKNOWN',
      className: 'border-wood-500 bg-espresso-900 text-parchment-300',
    }
  );
}

export function CluesTab({ clues, suspects, onOpenSuspects }: CluesTabProps) {
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [selectedClue, setSelectedClue] = useState<Clue | null>(null);

  if (clues.length === 0) {
    return (
      <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
        No evidence clues recorded yet.
      </div>
    );
  }

  const suspectNameById = new Map(suspects.map((s) => [s.suspect_id, s.name]));

  const togglePin = (clueId: string) => {
    setPinnedIds((prev) =>
      prev.includes(clueId) ? prev.filter((id) => id !== clueId) : [...prev, clueId],
    );
  };

  return (
    <div className="space-y-3.5">
      {clues.map((clue) => {
        const isPinned = pinnedIds.includes(clue.clue_id);

        return (
          <article
            key={clue.clue_id}
            onClick={() => setSelectedClue(clue)}
            className={`relative cursor-pointer border-2 p-5 shadow-dossier transition-all ${
              isPinned
                ? 'border-brass-400 bg-espresso-700'
                : 'border-wood-500 bg-espresso-800 hover:border-brass-500/70'
            }`}
          >
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="border border-brass-500/50 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-brass-300">
                    EVIDENCE // {clue.clue_id}
                  </span>
                  {isPinned && (
                    <span className="border border-brass-400 bg-brass-500/20 px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-brass-300">
                      PINNED
                    </span>
                  )}
                </div>

                <p className="text-base font-medium leading-relaxed text-parchment-100">
                  &ldquo;{clue.description}&rdquo;
                </p>
              </div>

              <div className="flex flex-col items-end gap-2.5">
                <button
                  type="button"
                  onClick={(event) => {
                    event.stopPropagation();
                    togglePin(clue.clue_id);
                  }}
                  className={`border-2 px-3 py-1 font-mono text-[11px] font-bold uppercase tracking-wider transition ${
                    isPinned
                      ? 'border-brass-300/70 bg-gradient-to-b from-brass-400 to-brass-700 text-espresso-950 shadow-brassBtn'
                      : 'border-wood-500 bg-espresso-900 text-parchment-200 hover:border-brass-400 hover:text-brass-300'
                  }`}
                >
                  {isPinned ? 'Unpin' : 'Pin Clue'}
                </button>

                <div className="flex flex-wrap justify-end gap-1.5">
                  {clue.linked_suspect_ids.map((suspectId) => {
                    const suspectName = suspectNameById.get(suspectId) ?? suspectId;
                    return (
                      <span
                        key={suspectId}
                        className="border border-wood-500 bg-espresso-900 px-2.5 py-0.5 font-mono text-xs font-semibold text-brass-300"
                      >
                        SUSPECT: {suspectName}
                      </span>
                    );
                  })}
                </div>
              </div>
            </div>
          </article>
        );
      })}

      {/* Clue detail modal */}
      {selectedClue && (
        <div
          role="dialog"
          aria-modal="true"
          onClick={() => setSelectedClue(null)}
          className="fixed inset-0 z-40 flex items-center justify-center bg-black/70 p-4"
        >
          <div
            onClick={(event) => event.stopPropagation()}
            className="w-full max-w-lg border-2 border-wood-500 bg-espresso-800 p-6 shadow-dossier"
          >
            <div className="flex items-start justify-between gap-4 border-b-2 border-wood-600 pb-3">
              <div>
                <span className="border border-brass-500/50 bg-espresso-900 px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-brass-300">
                  EVIDENCE // {selectedClue.clue_id}
                </span>
                <h2 className="mt-2 text-lg font-bold text-parchment-100">
                  {selectedClue.description}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => setSelectedClue(null)}
                className="border-2 border-wood-500 bg-espresso-900 px-2.5 py-0.5 font-mono text-xs font-bold text-parchment-200 hover:border-brass-400 hover:text-brass-300"
              >
                ✕
              </button>
            </div>

            <dl className="mt-4 space-y-4 text-sm">
              <div className="flex items-center justify-between">
                <dt className="font-mono text-xs uppercase tracking-wider text-parchment-300">
                  Reliability
                </dt>
                <dd>
                  {(() => {
                    const info = reliabilityInfo(selectedClue.reliability);
                    return (
                      <span
                        className={`border px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider ${info.className}`}
                      >
                        {info.label}
                      </span>
                    );
                  })()}
                </dd>
              </div>

              <div>
                <dt className="font-mono text-xs uppercase tracking-wider text-parchment-300">
                  Source
                </dt>
                <dd className="mt-1 text-parchment-100">
                  {selectedClue.source ? selectedClue.source : 'No source recorded'}
                </dd>
              </div>

              <div>
                <dt className="font-mono text-xs uppercase tracking-wider text-parchment-300">
                  Linked Suspects
                </dt>
                <dd className="mt-2 flex flex-wrap gap-1.5">
                  {selectedClue.linked_suspect_ids.length > 0 ? (
                    selectedClue.linked_suspect_ids.map((suspectId) => {
                      const suspectName = suspectNameById.get(suspectId) ?? suspectId;
                      return (
                        <button
                          key={suspectId}
                          type="button"
                          onClick={() => {
                            setSelectedClue(null);
                            onOpenSuspects();
                          }}
                          className="border border-wood-500 bg-espresso-900 px-2.5 py-0.5 font-mono text-xs font-semibold text-brass-300 transition hover:border-brass-400 hover:text-brass-300"
                        >
                          {suspectName}
                        </button>
                      );
                    })
                  ) : (
                    <span className="font-mono text-xs text-parchment-300/60">None linked</span>
                  )}
                </dd>
              </div>

              <div>
                <dt className="font-mono text-xs uppercase tracking-wider text-parchment-300">
                  Linked Events
                </dt>
                <dd className="mt-1 font-mono text-xs text-parchment-300/60">No linked events</dd>
              </div>
            </dl>
          </div>
        </div>
      )}
    </div>
  );
}
