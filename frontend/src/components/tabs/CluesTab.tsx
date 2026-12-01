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
      <div className="rounded-xl border-2 border-dashed border-slate-800 bg-obsidian-900/70 p-8 text-center font-mono text-xs uppercase tracking-wider text-slate-400">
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
            className={`relative rounded-xl border-2 p-5 shadow-dossier transition-all ${
              isPinned
                ? 'border-amber-400/70 bg-obsidian-900'
                : 'border-slate-800 bg-obsidian-900/90 hover:border-slate-700'
            }`}
          >
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="rounded border border-cyan-500/40 bg-cyan-500/10 px-2 py-0.5 font-mono text-[11px] font-semibold uppercase tracking-wider text-cyan-300">
                    EVIDENCE // {clue.clue_id}
                  </span>
                  {isPinned && (
                    <span className="rounded border border-amber-400/50 bg-amber-500/15 px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-amber-300">
                      PINNED
                    </span>
                  )}
                </div>

                <p className="text-base leading-relaxed text-parchment-100">
                  &ldquo;{clue.description}&rdquo;
                </p>
              </div>

              <div className="flex flex-col items-end gap-2.5">
                <button
                  type="button"
                  onClick={() => togglePin(clue.clue_id)}
                  className={`rounded-lg border px-3 py-1 font-mono text-[11px] font-semibold uppercase tracking-wider transition ${
                    isPinned
                      ? 'border-amber-400 bg-amber-500 text-obsidian-950'
                      : 'border-slate-700 bg-obsidian-800 text-slate-300 hover:border-amber-400/60 hover:text-amber-300'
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
                        className="rounded border border-amber-500/35 bg-amber-500/10 px-2.5 py-0.5 font-mono text-xs font-medium text-amber-300"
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
