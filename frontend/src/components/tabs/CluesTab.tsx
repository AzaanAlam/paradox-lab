import { useState } from 'react';
import type { Clue, Suspect } from '../../types/case';

interface CluesTabProps {
  clues: Clue[];
  suspects: Suspect[];
}

export function CluesTab({ clues, suspects }: CluesTabProps) {
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);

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
            className={`relative border-2 p-5 shadow-dossier transition-all ${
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
                  onClick={() => togglePin(clue.clue_id)}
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
    </div>
  );
}
