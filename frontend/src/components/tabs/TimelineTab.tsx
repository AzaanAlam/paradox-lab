import type { TimelineEvent } from '../../types/case';

interface TimelineTabProps {
  events: TimelineEvent[];
}

export function TimelineTab({ events }: TimelineTabProps) {
  if (events.length === 0) {
    return (
      <div className="border-2 border-dashed border-wood-500 bg-espresso-800/80 p-8 text-center font-mono text-xs uppercase tracking-wider text-parchment-300">
        No timeline events logged yet.
      </div>
    );
  }

  const sortedEvents = [...events].sort((a, b) => a.time.localeCompare(b.time));

  return (
    <ol className="relative space-y-5 border-l-4 border-brass-500 pl-7">
      {sortedEvents.map((event) => (
        <li key={event.event_id} className="relative">
          <span
            aria-hidden="true"
            className="absolute -left-[37px] top-5 flex h-4 w-4 items-center justify-center rounded-full border-2 border-espresso-900 bg-brass-400"
          >
            <span className="h-1.5 w-1.5 rounded-full bg-espresso-950" />
          </span>

          <article className="border-2 border-wood-500 bg-espresso-800 p-5 shadow-dossier transition-colors hover:border-brass-400">
            <div className="flex flex-wrap items-center gap-2.5 font-mono">
              <span className="border border-brass-500/60 bg-espresso-900 px-2.5 py-0.5 text-xs font-bold text-brass-300">
                {event.time}
              </span>
              <span className="border border-sage-700 bg-sage-500/20 px-2.5 py-0.5 text-xs font-bold uppercase tracking-wider text-sage-400">
                LOC // {event.location}
              </span>
              <span className="ml-auto text-[11px] uppercase tracking-wider text-parchment-300/70">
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
