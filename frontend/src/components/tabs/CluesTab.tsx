import { useState } from 'react';
import type { Clue, Suspect, TimelineEvent } from '../../types/case';

interface CluesTabProps {
  clues: Clue[];
  suspects: Suspect[];
  timeline: TimelineEvent[];
  disabledClueIds: string[];
  onToggleDisableClue: (clueId: string) => void;
  onInspectClue: (clueId: string) => void;
  onOpenSuspects: () => void;
  onOpenTimeline: () => void;
}

// All 5 proposal evidence labels with crisp badge styling on parchment.
const RELIABILITY_TONES: Record<string, { label: string; className: string }> = {
  verified: {
    label: 'ESTABLISHED FACT',
    className: 'border-emerald-700 bg-emerald-100 text-emerald-900',
  },
  supported: {
    label: 'SUPPORTED INFERENCE',
    className: 'border-sky-700 bg-sky-100 text-sky-900',
  },
  unverified: {
    label: 'UNVERIFIED CLAIM',
    className: 'border-amber-700 bg-amber-100 text-amber-900',
  },
  uncertain: {
    label: 'UNVERIFIED CLAIM',
    className: 'border-amber-700 bg-amber-100 text-amber-900',
  },
  contradiction: {
    label: 'CONTRADICTION',
    className: 'border-rose-700 bg-rose-100 text-rose-900',
  },
  unresolved: {
    label: 'UNRESOLVED',
    className: 'border-stone-600 bg-stone-200 text-stone-800',
  },
};

function reliabilityInfo(reliability?: string | null) {
  const key = (reliability ?? '').trim().toLowerCase();
  return (
    RELIABILITY_TONES[key] ?? {
      label: 'UNRESOLVED',
      className: 'border-stone-500 bg-stone-200 text-stone-800',
    }
  );
}

export function CluesTab({
  clues,
  suspects,
  timeline,
  disabledClueIds,
  onToggleDisableClue,
  onInspectClue,
  onOpenSuspects,
  onOpenTimeline,
}: CluesTabProps) {
  const [pinnedIds, setPinnedIds] = useState<string[]>([]);
  const [selectedClue, setSelectedClue] = useState<Clue | null>(null);

  if (clues.length === 0) {
    return (
      <div className="notebook-paper p-8 text-center font-typewriter text-sm text-[#634636]">
        No evidence clues recorded yet.
      </div>
    );
  }

  const suspectNameById = new Map(suspects.map((s) => [s.suspect_id, s.name]));
  const eventById = new Map(timeline.map((ev) => [ev.event_id, ev]));

  const togglePin = (clueId: string) => {
    setPinnedIds((prev) =>
      prev.includes(clueId) ? prev.filter((id) => id !== clueId) : [...prev, clueId],
    );
  };

  const openClue = (clue: Clue) => {
    setSelectedClue(clue);
    onInspectClue(clue.clue_id);
  };

  return (
    <div className="animate-page-in notebook-paper p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b-2 border-[#c9b084] pb-2">
        <h2 className="font-pixel text-2xl font-bold text-[#261811]">Evidence File</h2>
        <span className="font-typewriter text-xs text-[#634636]">
          Click any clue to inspect source &amp; linked events
        </span>
      </div>

      <div className="grid gap-3 md:grid-cols-2">
        {clues.map((clue, idx) => {
          const isPinned = pinnedIds.includes(clue.clue_id);
          const isDisabled = disabledClueIds.includes(clue.clue_id);
          const rel = reliabilityInfo(clue.reliability);

          return (
            <article
              key={clue.clue_id}
              onClick={() => openClue(clue)}
              style={{ animationDelay: `${idx * 35}ms` }}
              className={`animate-card-pop relative cursor-pointer border-2 p-3.5 shadow-sm transition-all hover:-translate-y-0.5 ${
                isDisabled
                  ? 'border-dashed border-rose-600 bg-rose-50/70 opacity-75'
                  : isPinned
                    ? 'border-[#6d3cd4] bg-[#f5edff]'
                    : 'border-[#b99b6d] bg-[#faf3e1] hover:border-[#6d3cd4]'
              }`}
            >
              <div className="flex flex-wrap items-center justify-between gap-1.5">
                <div className="flex flex-wrap items-center gap-1.5">
                  <span className="border border-[#5a3b24] bg-[#261811] px-1.5 py-0.5 font-mono text-[10px] font-bold uppercase text-[#f5cb73]">
                    {clue.clue_id}
                  </span>
                  <span className={`border px-1.5 py-0.5 font-mono text-[10px] font-bold ${rel.className}`}>
                    {rel.label}
                  </span>
                  {isDisabled && (
                    <span className="border border-rose-700 bg-rose-600 px-1.5 py-0.5 font-mono text-[10px] font-bold text-white">
                      IGNORED
                    </span>
                  )}
                </div>

                <div className="flex items-center gap-1">
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      togglePin(clue.clue_id);
                    }}
                    className={`border px-2 py-0.5 font-mono text-[10px] font-bold uppercase ${
                      isPinned
                        ? 'border-[#4c1d95] bg-[#6d3cd4] text-white'
                        : 'border-[#9b7a56] bg-[#ead9b6] text-[#3a271b] hover:bg-white'
                    }`}
                  >
                    {isPinned ? 'Pinned' : 'Pin'}
                  </button>
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      onToggleDisableClue(clue.clue_id);
                    }}
                    title="What-If: toggle clue reliability"
                    className={`border px-2 py-0.5 font-mono text-[10px] font-bold uppercase ${
                      isDisabled
                        ? 'border-emerald-700 bg-emerald-600 text-white'
                        : 'border-rose-700/70 bg-rose-50 text-rose-800 hover:bg-rose-100'
                    }`}
                  >
                    {isDisabled ? 'Restore' : 'Doubt?'}
                  </button>
                </div>
              </div>

              <p
                className={`mt-2 font-typewriter text-sm font-medium leading-snug text-[#261811] ${
                  isDisabled ? 'line-through' : ''
                }`}
              >
                &ldquo;{clue.description}&rdquo;
              </p>

              <div className="mt-2.5 flex flex-wrap items-center justify-between gap-2 text-[11px] font-mono text-[#634636]">
                <span className="truncate">Src: {clue.source || 'Field Note'}</span>
                <div className="flex flex-wrap gap-1">
                  {clue.linked_suspect_ids.map((sid) => (
                    <span
                      key={sid}
                      className="border border-[#9b7a56] bg-[#ead9b6] px-1.5 py-0.5 font-bold text-[#261811]"
                    >
                      {suspectNameById.get(sid) ?? sid}
                    </span>
                  ))}
                </div>
              </div>
            </article>
          );
        })}
      </div>

      {/* Evidence Detail Modal */}
      {selectedClue && (
        <div
          role="dialog"
          aria-modal="true"
          onClick={() => setSelectedClue(null)}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/65 p-4"
        >
          <div
            onClick={(event) => event.stopPropagation()}
            className="animate-card-pop notebook-paper w-full max-w-lg border-[3px] border-[#3d2316] p-6 shadow-2xl"
          >
            <div className="flex items-start justify-between gap-4 border-b-2 border-[#c9b084] pb-3">
              <div>
                <span className="border border-[#5a3b24] bg-[#261811] px-2 py-0.5 font-mono text-[11px] font-bold uppercase tracking-wider text-[#f5cb73]">
                  EVIDENCE // {selectedClue.clue_id}
                </span>
                <h3 className="mt-2 font-pixel text-xl font-bold text-[#261811]">
                  {selectedClue.description}
                </h3>
              </div>
              <button
                type="button"
                onClick={() => setSelectedClue(null)}
                className="border-2 border-[#3d2316] bg-[#ead8b7] px-2.5 py-0.5 font-mono text-xs font-bold text-[#261811] hover:bg-white"
              >
                ✕
              </button>
            </div>

            <dl className="mt-4 space-y-4 font-typewriter text-sm">
              <div className="flex items-center justify-between">
                <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                  Reliability
                </dt>
                <dd className="flex items-center gap-2">
                  {(() => {
                    const info = reliabilityInfo(selectedClue.reliability);
                    return (
                      <span
                        className={`animate-stamp-slam border-2 px-2 py-0.5 font-mono text-[11px] font-bold ${info.className}`}
                      >
                        {info.label}
                      </span>
                    );
                  })()}
                  {selectedClue.reliability_score !== undefined &&
                    selectedClue.reliability_score !== null && (
                      <span className="font-mono text-xs font-bold text-[#3a271b]">
                        {Math.round(selectedClue.reliability_score * 100)}%
                      </span>
                    )}
                </dd>
              </div>

              <div>
                <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                  Source
                </dt>
                <dd className="mt-1 border border-[#c9b084] bg-[#faf3e1] px-3 py-1.5 font-bold text-[#261811]">
                  {selectedClue.source || 'Case Dossier Field Report'}
                </dd>
              </div>

              {(selectedClue.time || selectedClue.location) && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                      Time
                    </dt>
                    <dd className="mt-1 font-bold text-[#261811]">{selectedClue.time || 'Unspecified'}</dd>
                  </div>
                  <div>
                    <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                      Location
                    </dt>
                    <dd className="mt-1 font-bold capitalize text-[#261811]">
                      {selectedClue.location || 'Unspecified'}
                    </dd>
                  </div>
                </div>
              )}

              <div>
                <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                  Linked Suspects
                </dt>
                <dd className="mt-2 flex flex-wrap gap-1.5">
                  {selectedClue.linked_suspect_ids.length > 0 ? (
                    selectedClue.linked_suspect_ids.map((sid) => (
                      <button
                        key={sid}
                        type="button"
                        onClick={() => {
                          setSelectedClue(null);
                          onOpenSuspects();
                        }}
                        className="border-2 border-[#5a3b24] bg-[#ead9b6] px-2.5 py-0.5 font-mono text-xs font-bold text-[#261811] hover:bg-white"
                      >
                        {suspectNameById.get(sid) ?? sid}
                      </button>
                    ))
                  ) : (
                    <span className="font-mono text-xs text-[#634636]">None linked</span>
                  )}
                </dd>
              </div>

              <div>
                <dt className="font-mono text-xs font-bold uppercase tracking-wider text-[#634636]">
                  Linked Events
                </dt>
                <dd className="mt-2 flex flex-wrap gap-1.5">
                  {selectedClue.linked_event_ids && selectedClue.linked_event_ids.length > 0 ? (
                    selectedClue.linked_event_ids.map((evId) => {
                      const ev = eventById.get(evId);
                      return (
                        <button
                          key={evId}
                          type="button"
                          onClick={() => {
                            setSelectedClue(null);
                            onOpenTimeline();
                          }}
                          className="border-2 border-emerald-700 bg-emerald-50 px-2.5 py-1 text-left font-mono text-xs font-bold text-emerald-900 hover:bg-emerald-100"
                        >
                          {ev ? `${ev.time} · ${ev.description} (${ev.location})` : evId}
                        </button>
                      );
                    })
                  ) : (
                    <span className="font-mono text-xs text-[#634636]">No direct event link</span>
                  )}
                </dd>
              </div>
            </dl>
          </div>
        </div>
      )}
    </div>
  );
}
