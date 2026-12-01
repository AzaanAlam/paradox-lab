import type { TimelineEvent } from '../../types/case';

interface TimelineTabProps {
  events: TimelineEvent[];
}

export function TimelineTab({ events }: TimelineTabProps) {
  if (events.length === 0) {
    return (
      <div className="rounded-xl border-2 border-dashed border-slate-800 bg-obsidian-900/70 p-8 text-center font-mono text-xs uppercase tracking-wider text-slate-400">
        No timeline events logged yet.
      </div>
    );
  }

  const sortedEvents = [...events].sort((a, b) => a.time.localeCompare(b.time));

  return (
    <ol className="relative space-y-5 border-l-2 border-dashed border-slate-700 pl-7">
      {sortedEvents.map((event) => (
        <li key={event.event_id} className="relative">
          <span
            aria-hidden="true"
            className="absolute -left-[35px] top-5 flex h-4 w-4 items-center justify-center rounded-full border-2 border-amber-400 bg-obsidian-950 shadow-[0_0_10px_rgba(245,158,11,0.65)]"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-amber-400" />
          </span>

          <article className="rounded-xl border-2 border-slate-800 bg-obsidian-900/95 p-5 shadow-dossier transition-colors hover:border-slate-700">
            <div className="flex flex-wrap items-center gap-2.5 font-mono">
              <span className="rounded border border-amber-500/40 bg-amber-500/15 px-2.5 py-0.5 text-xs font-bold text-amber-300">
                {event.time}
              </span>
              <span className="rounded border border-emerald-500/35 bg-emerald-500/10 px-2.5 py-0.5 text-xs uppercase tracking-wider text-emerald-300">
                LOC // {event.location}
              </span>
              <span className="ml-auto text-[11px] uppercase tracking-wider text-slate-500">
                LOG #{event.event_id}
              </span>
            </div>

            <p className="mt-3 text-base text-parchment-100">{event.description}</p>
          </article>
        </li>
      ))}
    </ol>
  );
}
